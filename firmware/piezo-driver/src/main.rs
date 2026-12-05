//! Piezo driver: X-NUCLEO-IHM08M1 on a NUCLEO-G474RE as a full bridge (OUT2/OUT3) into a ferrite
//! step-up transformer and the piezo ring. Start with button B1: frequency sweep 100-200 kHz with
//! current measurement over the board's shunt, main resonance = current maximum, then bursts at that
//! frequency (audible tones and atomization pulses). B1 stops. The bridge never runs below
//! f_min = U * 3501 Hz/V (transformer saturation). Comments below are in German.
//!
//! Flash: cargo run --release (probe-rs, see .cargo/config.toml)
#![no_std]
#![no_main]

use defmt::{info, warn};
use embassy_executor::Spawner;
use embassy_stm32::adc::{Adc, AdcChannel, AnyAdcChannel, SampleTime};
use embassy_stm32::gpio::{Input, Level, Output, OutputType, Pull, Speed};
use embassy_stm32::pac;
use embassy_stm32::peripherals::{ADC1, TIM1};
use embassy_stm32::rcc::{Pll, PllMul, PllPreDiv, PllRDiv, PllSource, Sysclk};
use embassy_stm32::time::{Hertz, khz};
use embassy_stm32::timer::complementary_pwm::{ComplementaryPwm, ComplementaryPwmPin};
use embassy_stm32::timer::simple_pwm::PwmPin;
use embassy_stm32::timer::Channel;
use embassy_stm32::timer::low_level::{CountingMode, OutputPolarity};
use embassy_time::{Duration, Instant, Timer};
use {defmt_rtt as _, panic_probe as _};

const CH: [Channel; 3] = [Channel::Ch1, Channel::Ch2, Channel::Ch3];
const NAME: [&str; 3] = ["OUT1 (U)", "OUT2 (V)", "OUT3 (W)"];
/// Abbruch, wenn der Shunt-Verstärker mehr als 1,4 V vom Ruhewert abweicht (Rohwert-Differenz)
const DEV_ABBRUCH: u32 = 1700;

fn mv(raw: u32) -> u32 {
    raw * 3300 / 4095
}

/// Strommessung über die Shunt-Verstärker des Boards. JP1 (Bias) ist gesteckt, der Ausgang liegt
/// im Ruhezustand bei ca. 1,7 V; gemessen wird die Abweichung davon, gleichgerichtet gemittelt.
struct Messung {
    adc: Adc<'static, ADC1>,
    strom_u: AnyAdcChannel<'static, ADC1>,
    strom_v: AnyAdcChannel<'static, ADC1>,
    vbus: AnyAdcChannel<'static, ADC1>,
    temp: AnyAdcChannel<'static, ADC1>,
    /// Ruhewerte (roh) der beiden Verstärker
    off_u: u32,
    off_v: u32,
}

struct Ergebnis {
    /// mittlere Abweichung vom Ruhewert in 0,1 mV (Ausgang des Verstärkers)
    dev_u: u32,
    dev_v: u32,
    /// größte Einzelabweichung in mV
    max_mv: u32,
    vbus_mv: u32,
    abbruch: bool,
    n: u32,
    dauer_us: u32,
}

impl Messung {
    fn lies(&mut self, v: bool) -> u32 {
        let ch = if v { &mut self.strom_v } else { &mut self.strom_u };
        self.adc.blocking_read(ch, SampleTime::CYCLES47_5) as u32
    }

    /// Ruhewerte bestimmen (Brücke aus)
    fn kalibrieren(&mut self) {
        let (mut su, mut sv) = (0u32, 0u32);
        for _ in 0..512 {
            su += self.lies(false);
            sv += self.lies(true);
        }
        self.off_u = su / 512;
        self.off_v = sv / 512;
    }

    /// Mittelwert über `ms` Millisekunden messen (blockierend)
    fn fenster(&mut self, ms: u64) -> Ergebnis {
        let start = Instant::now();
        let ende = start + Duration::from_millis(ms);
        let (mut su, mut sv, mut n, mut max) = (0u64, 0u64, 0u32, 0u32);
        let (mut folge, mut abbruch) = (0u32, false);
        // erste Werte nach dem Kanalwechsel verwerfen
        for _ in 0..4 {
            self.lies(false);
            self.lies(true);
        }
        while Instant::now() < ende {
            let u = self.lies(false);
            let v = self.lies(true);
            let du = u.abs_diff(self.off_u);
            let dv = v.abs_diff(self.off_v);
            su += du as u64;
            sv += dv as u64;
            n += 1;
            let m = du.max(dv);
            if m > max {
                max = m;
            }
            if m > DEV_ABBRUCH {
                folge += 1;
                if folge >= 3 {
                    abbruch = true;
                    break;
                }
            } else {
                folge = 0;
            }
        }
        let vb = self.adc.blocking_read(&mut self.vbus, SampleTime::CYCLES247_5) as u32;

        let nn = n.max(1) as u64;
        Ergebnis {
            dev_u: (su * 33000 / 4095 / nn) as u32,
            dev_v: (sv * 33000 / 4095 / nn) as u32,
            max_mv: mv(max),
            vbus_mv: mv(vb) * 19,
            abbruch,
            n,
            dauer_us: (Instant::now() - start).as_micros() as u32,
        }
    }
}

struct Bruecke {
    pwm: ComplementaryPwm<'static, TIM1>,
}

impl Bruecke {
    fn ocm_mode2(kanal: usize, mode2: bool) {
        let v = if mode2 {
            pac::timer::vals::Ocm::PWM_MODE2
        } else {
            pac::timer::vals::Ocm::PWM_MODE1
        };
        pac::TIM1.ccmr_output(kanal / 2).modify(|w| w.set_ocm(kanal % 2, v));
    }

    /// Alles aus: High-Sides aus, Low-Sides an (Duty 0, Modus 1).
    fn aus(&mut self) {
        for (i, c) in CH.iter().enumerate() {
            self.pwm.set_duty(*c, 0);
            Self::ocm_mode2(i, false);
        }
    }

    /// Vollbrücke zwischen Phase `a` und `b` mit Frequenz f; die dritte Phase bleibt auf Low.
    fn ein(&mut self, a: usize, b: usize, f: u32) {
        self.aus();
        self.pwm.set_frequency(Hertz(f));
        pac::TIM1.egr().write(|w| w.set_ug(true));
        let half = self.pwm.get_max_duty() / 2;
        Self::ocm_mode2(b, true);
        self.pwm.set_duty(CH[a], half);
        self.pwm.set_duty(CH[b], half);
    }

    /// Niedrigste zulässige Frequenz für den Übertrager (14 Wdg., A_e 51 mm², B <= 0,1 T)
    /// bei Brückenspannung `u_mv`: f >= U / (4 * N * A_e * B) = U * 3501 Hz/V
    fn f_min(u_mv: u32) -> u32 {
        u_mv * 3501 / 1000
    }

    /// Vollbrücke nur oberhalb der Sättigungsgrenze des Übertragers
    fn ein_sicher(&mut self, a: usize, b: usize, f: u32, u_mv: u32) {
        if f < Self::f_min(u_mv) {
            warn!("{} Hz unter f_min {} Hz bei {} mV: Kern saettigt, nicht gestartet", f, Self::f_min(u_mv), u_mv);
            return;
        }
        self.ein(a, b, f);
    }

    /// Nur Zweig `a` gibt Einzelpulse von `t_ns` (inkl. Totzeit) mit Wiederholfrequenz f.
    /// Spannungszeitfläche je Puls U * t: bei 20 V und 4 µs ca. 0,11 T Hub im Kern.
    fn puls(&mut self, a: usize, t_ns: u32, f: u32) {
        self.aus();
        self.pwm.set_frequency(Hertz(f));
        pac::TIM1.egr().write(|w| w.set_ug(true));
        let duty = (self.pwm.get_max_duty() as u64 * t_ns as u64 * f as u64 / 1_000_000_000) as u32;
        self.pwm.set_duty(CH[a], duty.max(1) as _);
    }

    /// Nur Zweig `a` taktet mit Tastgrad `d` %, die anderen bleiben unten (Low-Side an).
    fn zweig(&mut self, a: usize, d: u32, f: u32, u_mv: u32) {
        // Kondensator nimmt den Gleichanteil, am Übertrager liegt höchstens U/2
        if f < Self::f_min(u_mv / 2) {
            warn!("{} Hz zu niedrig, nicht gestartet", f);
            return;
        }
        self.aus();
        self.pwm.set_frequency(Hertz(f));
        pac::TIM1.egr().write(|w| w.set_ug(true));
        let duty = self.pwm.get_max_duty() as u32 * d / 100;
        self.pwm.set_duty(CH[a], duty as _);
    }
}

#[embassy_executor::main]
async fn main(_spawner: Spawner) {
    let mut cfg = embassy_stm32::Config::default();
    // 16 MHz HSI / 4 * 85 / 2 = 170 MHz Systemtakt (Timer-Auflösung 5,9 ns)
    cfg.rcc.hsi = true;
    cfg.rcc.pll = Some(Pll {
        source: PllSource::HSI,
        prediv: PllPreDiv::DIV4,
        mul: PllMul::MUL85,
        divp: None,
        divq: None,
        divr: Some(PllRDiv::DIV2),
    });
    cfg.rcc.sys = Sysclk::PLL1_R;
    cfg.rcc.boost = true;
    cfg.rcc.mux.adc12sel = embassy_stm32::rcc::mux::Adcsel::SYS;
    let p = embassy_stm32::init(cfg);
    info!("Trockentest Uebertrager-Primaerseite, IHM08M1 auf NUCLEO-G474RE (170 MHz)");

    let mut pwm = ComplementaryPwm::new(
        p.TIM1,
        Some(PwmPin::new(p.PA8, OutputType::PushPull)),
        Some(ComplementaryPwmPin::new(p.PA7, OutputType::PushPull)),
        Some(PwmPin::new(p.PA9, OutputType::PushPull)),
        Some(ComplementaryPwmPin::new(p.PB0, OutputType::PushPull)),
        Some(PwmPin::new(p.PA10, OutputType::PushPull)),
        Some(ComplementaryPwmPin::new(p.PB1, OutputType::PushPull)),
        None,
        None,
        khz(130),
        CountingMode::EdgeAlignedUp,
    );
    // L6398: HIN aktiv high, LIN aktiv low
    for c in CH {
        pwm.set_main_polarity(c, OutputPolarity::ActiveHigh);
        pwm.set_complementary_polarity(c, OutputPolarity::ActiveLow);
        pwm.set_duty(c, 0);
    }
    pwm.set_dead_time(30); // Platzhalter, die echte Totzeit setzt totzeit_ns() darunter
    // 1 µs: Gate-Netzwerk 100/56 Ohm + STL220N6F7 schaltet langsam; mit 180 ns gemessen
    // Querstrom ca. 3,5 A bei 100 kHz (Shunt-Mittel 181 mV), ab 750 ns weg (< 7 mV).
    totzeit_ns(1000);
    for c in CH {
        pwm.enable(c);
    }
    let mut led = Output::new(p.PA5, Level::Low, Speed::Low);
    let mut br = Bruecke { pwm };
    br.aus();

    let mut m = Messung {
        adc: Adc::new(p.ADC1, Default::default()),
        strom_u: p.PA0.degrade_adc(),
        strom_v: p.PC1.degrade_adc(),
        vbus: p.PA1.degrade_adc(),
        temp: p.PC2.degrade_adc(),
        off_u: 0,
        off_v: 0,
    };

    let taste = Input::new(p.PC13, Pull::None);
    Timer::after(Duration::from_millis(1500)).await;
    let ruhe = taste.is_high();

    // Registerstand TIM1 (MOE = Hauptausgang frei, CCER = Kanalfreigaben/Polaritäten)
    let bdtr = pac::TIM1.bdtr().read();
    info!(
        "TIM1: MOE {} DTG {} CCER {:#06x} ARR {}",
        bdtr.moe(),
        bdtr.dtg(),
        pac::TIM1.ccer().read().0,
        pac::TIM1.arr().read()
    );

    // ---- Hörtest mit Piezo (startet automatisch nach 3 s), danach Querstrom-Test.
    // Totzeit 1 µs: das Gate-Netzwerk des Boards (100 Ohm ein, 56 Ohm + Diode aus) schaltet langsam.
    info!("Start in 3 s ...");
    Timer::after(Duration::from_secs(3)).await;
    m.kalibrieren();
    let vb = m.fenster(5).vbus_mv;
    info!("Zwischenkreis {} mV", vb);
    if !(10_500..=26_000).contains(&vb) {
        warn!("Zwischenkreis ausserhalb 10,5-26 V: Netzteil an J1 prüfen, Abbruch");
        halt().await;
    }
    // ---- Last zwischen OUT2 und OUT3: Vollbrücke (1, 2).
    // 1) Durchlauf 100–200 kHz, je 20 ms an / 30 ms aus; Hauptresonanz = Strommaximum 135–150 kHz.
    // 2) Dauerlauf mit Tönen (Pakete mit hörbarer Wiederholrate) und Zerstäubungspulsen, bis Taste B1
    //    oder nach 10 Runden. Höchstens 50 % Einschaltdauer, Abbruch bei Spannungseinbruch.
    let (a, b) = (1usize, 2usize);
    let (mut f_haupt, mut s_max) = (143_000u32, 0u32);
    let mut f = 100_000u32;
    while f <= 200_000 {
        br.ein_sicher(a, b, f, vb);
        let r = m.fenster(20);
        br.aus();
        let s = r.dev_u + r.dev_v;
        info!("D {} {} {} {}", f / 1000, s, r.max_mv, r.vbus_mv);
        if r.abbruch || r.vbus_mv < vb * 8 / 10 {
            warn!("Abbruch bei {} Hz", f);
            halt().await;
        }
        if (135_000..=150_000).contains(&f) && s > s_max {
            (f_haupt, s_max) = (f, s);
        }
        Timer::after(Duration::from_millis(30)).await;
        f += 1000;
    }
    info!("Hauptresonanz (Strommaximum 135-150 kHz): {} Hz", f_haupt);
    Timer::after(Duration::from_secs(2)).await;

    // Programme: (Trägerfrequenz, an in µs, aus in µs, Dauer in s)
    let programme: [(u32, u64, u64, u64); 7] = [
        (f_haupt, 1000, 1000, 4), // Ton 500 Hz
        (f_haupt, 500, 500, 4),   // Ton 1 kHz
        (f_haupt, 250, 250, 4),   // Ton 2 kHz
        (f_haupt, 10_000, 40_000, 4), // Zerstäubungspulse 20 %
        (116_000, 500, 500, 3),
        (186_000, 500, 500, 3),
        (f_haupt + 3000, 500, 500, 3), // Antiresonanz zum Vergleich
    ];
    'runden: for runde in 1..=10 {
        for &(fc, an, aus, dauer) in programme.iter() {
            info!("Runde {}: {} Hz, {} us an / {} us aus, {} s", runde, fc, an, aus, dauer);
            led.set_high();
            let start = Instant::now();
            while Instant::now() - start < Duration::from_secs(dauer) {
                br.ein_sicher(a, b, fc, vb);
                Timer::after(Duration::from_micros(an)).await;
                br.aus();
                Timer::after(Duration::from_micros(aus)).await;
                if taste.is_high() != ruhe {
                    info!("Taste B1: Stopp");
                    break 'runden;
                }
            }
            led.set_low();
            let r = m.fenster(5);
            if r.vbus_mv < vb * 8 / 10 {
                warn!("Zwischenkreis eingebrochen ({} mV), Ende", r.vbus_mv);
                break 'runden;
            }
            Timer::after(Duration::from_millis(1500)).await;
        }
    }
    br.aus();
    led.set_low();
    info!("Fertig, Bruecke aus.");
    halt().await;
}

/// Totzeit des TIM1 in ns setzen (tDTS = 1/170 MHz = 5,88 ns, CKD = 1), zusätzlich zu den
/// ca. 320 ns des L6398.
fn totzeit_ns(ns: u32) {
    let t = ns * 170 / 1000;
    let dtg = if t <= 127 {
        t
    } else if t <= 255 {
        0x80 | ((t / 2).min(127) - 64)
    } else if t <= 504 {
        0xC0 | (t / 8 - 32)
    } else {
        0xE0 | (t / 16 - 32).min(31)
    };
    pac::TIM1.bdtr().modify(|w| w.set_dtg(dtg as u8));
}

async fn halt() -> ! {
    loop {
        Timer::after(Duration::from_secs(1)).await;
    }
}
