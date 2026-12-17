# PWM testbench

## How to run

From the `test` directory, run the RTL simulation:

```sh
make -B
python -m cocotb_tools.check_results results.xml
```

To run gatelevel simulation, first harden your project and copy `../runs/wokwi/results/final/verilog/gl/tt_um_frankhuang94_pwm8.v` to `gate_level_netlist.v`.

Set `PDK_ROOT` to the directory containing the installed `sky130A` PDK, then run:

```sh
make -B GATES=yes
python -m cocotb_tools.check_results results.xml
```

If you wish to save the waveform in VCD format instead of FST format, edit tb.v to use `$dumpfile("tb.vcd");` and then run:

```sh
make -B FST=
```

This will generate `tb.vcd` instead of `tb.fst`.

## How to view the waveform file

Using GTKWave

```sh
gtkwave tb.fst tb.gtkw
```

Using Surfer

```sh
surfer tb.fst
```
