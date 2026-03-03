`timescale 1ns/1ps
module quote_risk_core #(
    parameter int BASE_SPREAD_BPS = 8,
    parameter int MAX_POSITION = 200,
    parameter int INV_SENS_BPS = 30,
    parameter int VOL_WIDEN_BPS = 40
) (
    input  logic [31:0] mid_px,
    input  logic signed [15:0] position,
    input  logic [15:0] vol_bps,
    output logic        quote_enable,
    output logic [31:0] bid_px,
    output logic [31:0] ask_px,
    output logic [15:0] spread_bps,
    output logic signed [15:0] skew_bps
);

    logic [15:0] abs_pos;
    logic signed [31:0] skew_raw;
    logic [31:0] bid_off;
    logic [31:0] ask_off;
    logic [15:0] bid_bps;
    logic [15:0] ask_bps;
    logic [15:0] vol_widen;

    always_comb begin
        abs_pos = position[15] ? $unsigned(-position) : $unsigned(position);
        quote_enable = (abs_pos < MAX_POSITION[15:0]);

        vol_widen = 16'd0;
        spread_bps = 16'd0;
        skew_raw = 32'sd0;
        skew_bps = 16'sd0;
        bid_bps = 16'd0;
        ask_bps = 16'd0;
        bid_off = 32'd0;
        ask_off = 32'd0;
        bid_px = 32'd0;
        ask_px = 32'd0;

        if (quote_enable) begin
            vol_widen = (vol_bps * VOL_WIDEN_BPS) / 10000;
            spread_bps = BASE_SPREAD_BPS[15:0] + vol_widen;

            skew_raw = (position * INV_SENS_BPS) / ((MAX_POSITION == 0) ? 1 : MAX_POSITION);
            if (skew_raw > INV_SENS_BPS)
                skew_bps = INV_SENS_BPS[15:0];
            else if (skew_raw < -INV_SENS_BPS)
                skew_bps = -INV_SENS_BPS[15:0];
            else
                skew_bps = skew_raw[15:0];

            bid_bps = spread_bps + ((skew_bps > 0) ? $unsigned(skew_bps) : 16'd0);
            ask_bps = spread_bps + ((skew_bps < 0) ? $unsigned(-skew_bps) : 16'd0);

            bid_off = (mid_px * bid_bps) / 10000;
            ask_off = (mid_px * ask_bps) / 10000;

            bid_px = mid_px - bid_off;
            ask_px = mid_px + ask_off;

            if (bid_px >= ask_px)
                ask_px = bid_px + 1;
        end
    end
endmodule
