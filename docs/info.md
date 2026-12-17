## How it works

An 8-bit counter advances on every rising clock edge and wraps from 255 to 0.
The PWM output on `uo[0]` is high when the counter is below the stored 8-bit
duty value. The output is high for N of 256 clocks at a constant duty of N.
At the 10 MHz target clock, the PWM period is 25.6 microseconds.

Hold `rst_n` low across a rising clock edge to clear the counter and duty
register. Once reset is released, drive the desired duty value on `ui[7:0]`
and assert `uio[0]` across a rising edge to load it. Deassert load to hold the
value. Loading can change the output during the current PWM period.

## How to test

Apply a 10 MHz clock and reset the design. Program duty 64 and observe
`uo[0]` with an oscilloscope or logic analyzer. With load low, expect a 6.4 µs
high pulse every 25.6 µs. Try duty 0 for constant low and 255 for a 25.5 µs
high pulse followed by 0.1 µs low.

## External hardware

Use a Tiny Tapeout demo board or compatible digital I/O to supply the clock,
reset, duty data and load. Use an oscilloscope or logic analyzer to observe PWM.
