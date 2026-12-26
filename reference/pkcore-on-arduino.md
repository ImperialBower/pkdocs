# pkcore on an Arduino — spike findings (2026-09-26)

- **Written:** 26 September 2026
- **Read against:** Not recorded
- **State:** Findings. The plan that follows from them is pkcore [EPIC-89](https://github.com/ImperialBower/pkcore/blob/main/docs/epics/EPIC-89_Bare_Metal_Kernel.md)

## Verdict
pkcore itself: no. ckc-rs (the Cactus Kev evaluator, same lookup tables pkcore vendors in `src/lookups`): yes, on an ARM-based Arduino, after two small fixes.

## Why not pkcore
Not `no_std`, and making it so would be a big rewrite: `regex`, `bitvec` (std), `rand` (std), `uuid`, `indexmap`, `postcard/use-std`, `itertools`, and ~100 source files using `String`/`Vec`/`HashMap`. Kernel purity (no I/O) and `no_std`/no-alloc are separate goals; the purity work doesn't get pkcore onto bare metal.

## ckc-rs: two blockers found
Proof method: a `#![no_std]` staticlib with its own `#[panic_handler]`. If any dependency links std, the build fails with a duplicate `panic_impl`.
1. `strum = { features = ["derive"] }` turns on strum's default `std` feature. That hid problem 2. Fix: `default-features = false`.
2. `Two::chen_formula` calls `f32::ceil`, which needs std. Fix: a core-only ceil (`let t = points as i8; if f32::from(t) < points { t + 1 } else { t }`).
3. (A link error, not a compile error) `extern crate alloc;` is unconditional, so firmware would need a `#[global_allocator]`. No non-test code allocates. Fix: `#[cfg(test)] extern crate alloc;`.
With all three fixes, all 9,562 ckc-rs tests pass and the no_std proof links.

## Footprint (release, opt-level=s, LTO)
- Tables: FLUSHES 15,874 B + UNIQUE_5 15,874 B + PRODUCTS 19,552 B + VALUES 9,776 B = about 61 KB of flash
- Evaluator code: about 1 KB. Exhaustive heads-up equity driver: about 0.6 KB
- RAM: under 1 KB (a `[u32; 52]` live deck, recursion depth 5). No heap.

## Speed (measured on the host; the MCU numbers are estimates)
Host: about 530–820 ns per 7-card eval (each is 21 five-card evals, with a binary search in PRODUCTS).
AKs vs QQ preflop, exhaustive = 46.21% (correct). Boards: turn 44, flop 990, preflop 1,712,304.
Rough estimate for a 64–133 MHz Cortex-M: tens of µs per 7-card eval. Flop and turn equity come back in well under a second. Exhaustive preflop takes minutes, so use Monte Carlo or a precomputed chart there.

## Board choice
- AVR (Uno R3, Mega): no. They have 2–8 KB of RAM, and statics are copied to RAM unless placed in progmem. There is also a correctness problem: on AVR `usize` is 16 bits and `multiply_primes() as usize` truncates. The product table truncated to 16 bits is no longer sorted (4,693 distinct out of 4,888), so the binary search returns wrong ranks with no error.
- Good options: Nano 33 BLE (nRF52840), Nano RP2040 Connect, Uno R4 (RA4M1, 256 KB flash / 32 KB RAM), Nano ESP32 (esp-hal, Xtensa toolchain).

## Spike location
The `pkduino` workspace in a session scratchpad (not pushed): a no_std `heads_up()` equity kernel, a `proof` staticlib, and a host bench.
