`timescale 1ns/1ps
module quote_risk_core_tb;
    logic [31:0] mid_px;
    logic signed [15:0] position;
    logic [15:0] vol_bps;
    logic quote_enable;
    logic [31:0] bid_px, ask_px;
    logic [15:0] spread_bps;
    logic signed [15:0] skew_bps;

    quote_risk_core dut (
        .mid_px(mid_px),
        .position(position),
        .vol_bps(vol_bps),
        .quote_enable(quote_enable),
        .bid_px(bid_px),
        .ask_px(ask_px),
        .spread_bps(spread_bps),
        .skew_bps(skew_bps)
    );

    initial begin
        mid_px = 100000;
        vol_bps = 20;

        position = 0;
        #1;
        if (!quote_enable) $fatal(1, "quote_enable expected true");
        if (!(bid_px < ask_px)) $fatal(1, "bid<ask invariant failed");
        if (spread_bps == 0) $fatal(1, "spread should be non-zero");

        position = 200;
        #1;
        if (quote_enable) $fatal(1, "quote should disable at max position");

        position = -150;
        vol_bps = 100;
        #1;
        if (!quote_enable) $fatal(1, "quote should enable below max position");
        if (skew_bps >= 0) $fatal(1, "negative position should produce negative skew");

        $display("TB PASS");
        $finish;
    end
endmodule
