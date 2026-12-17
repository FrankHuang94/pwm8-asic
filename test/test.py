# SPDX-License-Identifier: Apache-2.0

import cocotb
from cocotb.triggers import Timer


CLOCK_HALF_NS = 50


def check_pins(dut, expected_pwm, context):
    assert int(dut.uo_out.value) == expected_pwm, context
    assert int(dut.uio_oe.value) == 0, "All bidirectional pins must be inputs"
    assert int(dut.uio_out.value) == 0, "Unused bidirectional outputs must be low"


async def cycle(dut, *, data=0, load=False, reset_n=True):
    dut.clk.value = 0
    dut.rst_n.value = int(reset_n)
    dut.ui_in.value = data
    dut.uio_in.value = 0xFE | int(load)
    await Timer(CLOCK_HALF_NS, unit="ns")
    dut.clk.value = 1
    await Timer(CLOCK_HALF_NS, unit="ns")


@cocotb.test()
async def test_reset_and_load(dut):
    dut.ena.value = 1
    await cycle(dut, data=255, load=True, reset_n=False)
    check_pins(dut, 0, "Reset takes precedence over load")
    await cycle(dut, data=255)
    check_pins(dut, 0, "Duty remains zero after reset")

    await cycle(dut, data=64, load=True)
    check_pins(dut, 1, "A load takes effect on the rising edge")
    await cycle(dut, data=0)
    check_pins(dut, 1, "Duty holds while load is low")

    dut.clk.value = 0
    dut.rst_n.value = 0
    dut.ui_in.value = 255
    dut.uio_in.value = 1
    await Timer(CLOCK_HALF_NS, unit="ns")
    check_pins(dut, 1, "Asserting synchronous reset before the edge leaves PWM high")
    await cycle(dut, data=255, load=True, reset_n=False)
    check_pins(dut, 0, "Rising edge under reset clears duty despite load")

    # Duty 2 loaded on the first edge after reset is high only at count 1.
    await cycle(dut, data=2, load=True)
    check_pins(dut, 1, "The first edge after reset advances count to 1")
    await cycle(dut)
    check_pins(dut, 0, "The second edge after reset advances count to 2")


@cocotb.test()
async def test_full_pwm_periods(dut):
    dut.ena.value = 1
    for duty in (0, 1, 64, 128, 192, 255):
        await cycle(dut, reset_n=False)
        for _ in range(255):
            await cycle(dut)

        # Load at the wrap to count 0. Check two periods to verify repetition.
        await cycle(dut, data=duty, load=True)
        for period in range(2):
            high_cycles = 0
            for count in range(256):
                check_pins(
                    dut, int(count < duty),
                    f"duty={duty}, period={period + 1}, count={count}",
                )
                high_cycles += int(dut.uo_out.value)
                # Change the bus without loading to verify the register holds.
                await cycle(dut, data=255 - duty)
            assert high_cycles == duty, f"duty={duty}, high cycles={high_cycles}"
            dut._log.info("Duty %d, period %d: %d/256 high", duty, period + 1, high_cycles)
