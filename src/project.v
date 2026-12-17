// SPDX-License-Identifier: Apache-2.0

`default_nettype none

module tt_um_frankhuang94_pwm8 (
    input  wire [7:0] ui_in,    // Dedicated inputs
    output wire [7:0] uo_out,   // Dedicated outputs
    input  wire [7:0] uio_in,   // IOs: Input path
    output wire [7:0] uio_out,  // IOs: Output path
    output wire [7:0] uio_oe,   // IOs: Enable path (active high: 0=input, 1=output)
    input  wire       ena,      // always 1 when the design is powered, so you can ignore it
    input  wire       clk,      // clock
    input  wire       rst_n     // reset_n - low to reset
);

  reg [7:0] counter;
  reg [7:0] duty;

  always @(posedge clk) begin
    if (!rst_n) begin
      counter <= 8'd0;
      duty <= 8'd0;
    end else begin
      counter <= counter + 8'd1;
      if (uio_in[0])
        duty <= ui_in;
    end
  end

  assign uo_out = {7'b0, (counter < duty)};
  assign uio_out = 8'b0;
  assign uio_oe = 8'b0;

  wire _unused = &{ena, uio_in[7:1], 1'b0};

endmodule
