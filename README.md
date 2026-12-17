# 8-bit PWM Controller

This Tiny Tapeout SKY130 design targets one tile and a 10 MHz input clock
(100 ns). Its free-running 8-bit counter wraps from 255 to 0, giving a PWM
period of 256 clocks (25.6 µs, or 39.0625 kHz at the target clock).

```text
ui_in[7:0] ──► 8-bit duty register ───┐
uio_in[0] ───►       load enable     ├──► counter < duty ──► uo_out[0]
                 8-bit counter ──────┘
clk, rst_n ──► Both registers
```

## Pins and operation

| Tiny Tapeout pin | Function |
| --- | --- |
| `clk` | Rising-edge clock, 10 MHz target |
| `rst_n` | Active-low synchronous reset |
| `ui_in[7:0]` | Duty data, bit 0 is the LSB |
| `uio_in[0]` | Active-high load input |
| `uo_out[0]` | PWM output |
| `uo_out[7:1]` | Driven low |
| `uio[7:1]` | Unused inputs. All `uio_oe` and `uio_out` bits are low. |
| `ena` | Tiny Tapeout select, unused by the core |

Hold reset low across a rising clock edge to clear both registers. With reset
released, raise load and hold the duty data stable across a rising edge to
capture it. With load low, the duty register holds its value. The counter
advances on every rising edge outside reset, including load edges.

PWM is high while the unsigned counter is below the stored duty value. A
constant duty value of N produces N high clocks per period. Zero gives 0% and
255 gives 255/256 (about 99.61%). A load can change the pulse already in progress.
For measurements, hold load low and measure a complete period after programming.

## Functional verification

With Python 3.11, Icarus Verilog and the packages in
[test/requirements.txt](test/requirements.txt), run from the repository root.

```sh
cd test
make -B
python -m cocotb_tools.check_results results.xml
```

The cloud run passed both cocotb tests with zero failures or skips. The tests
verified synchronous reset, reset priority, register load and hold, counter
rollover, and unused pin states. At duty settings 0, 1, 64, 128, 192 and 255,
each of two consecutive 256-clock periods had exactly the programmed number
of high clocks. Verilator RTL lint also passed with the template filename
warning disabled. Simulation generates `test/results.xml` and `test/tb.fst`.

## Physical build and review

1. Push the feature branch to the repository. In **Actions**, open the
   **test**, **docs**, and **gds** runs for that commit. The existing workflows
   trigger on push. To rerun on demand, select the workflow and branch under
   **Run workflow**. Expand the failed step first if a job fails.
2. Download **tt_submission** from a successful **gds** run. Open its
   `tt_submission/*.gds*` layout in KLayout, decompressing it first if needed.
   Use **gds_render** for a PNG preview. For the interactive viewer, configure
   **Settings → Pages → Build and deployment → Source → GitHub Actions** and
   open the deployed Pages URL once the **viewer** job succeeds.
3. Download **GDS_logs** and inspect the LibreLane outputs under
   `runs/wokwi/`. Check the cell usage and routing summaries in the Actions
   run. Review placed cell area and the die footprint against the one-tile
   allocation. Check the STA reports for setup and hold at the reported
   corners, using the 100 ns clock constraint. Review DRC and LVS reports
   alongside the **precheck** job summary and **precheck_reports** artifact.
   Review **gl_test** and **gatelevel_test_results** for the netlist simulation.
4. Before fabrication, confirm the intended shuttle and its submission
   requirements. Verify that GDS, precheck, gate-level simulation, timing,
   and physical checks pass for the exact submission commit, and review the
   pinout and datasheet. Fabrication requires a separate submission.

Physical verification, timing, area, and one-tile fit await the hosted build.
