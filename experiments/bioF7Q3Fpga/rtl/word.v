// 세포의 말 하나 (세포 × 맥락 × 지연). 제 줄, 제 세포, 제 상태만 본다. 온 회로의 신호는 clk, rst, leak(쉼) 셋뿐이다.
// 세기 w는 1/64 단위, 0~64. by, no는 단서의 꼬리표(4비트)이고 이름이 아니다.
module word #(parameter LW = 4, TW = 4) (
  input  wire          clk, rst, leak,
  // 맥락 줄에서: 켜졌나, 지금 울리는 결과 둘까지, 제가 겪은 것이 아니라 되부른 것인가
  input  wire          lit, quiet, a_on, b_on,
  input  wire [LW-1:0] a, b,
  input  wire [TW-1:0] tag,
  // 세포에서: 답이 되돌아옴, 남이 거든 말이 둘 넘나, 깎는 몫(1/16 단위), 빈 말을 채워도 되나
  input  wire          fire, fresh_ok, take,
  input  wire [4:0]    share,
  output wire          full, hit, sure, other,
  output wire [6:0]    w_o,
  output wire [LW-1:0] ev_o
);
  reg          v, nv;  reg [6:0] w;  reg [LW-1:0] ev;  reg [TW-1:0] by, no;
  assign full = v, w_o = w, ev_o = ev, sure = v && w >= 7'd13;                 // .2
  assign hit  = v && lit && ((a_on && a == ev) || (b_on && b == ev));
  assign other = hit && by != tag;                                             // 세포가 세는 "남이 거든 말"
  wire       echo = nv && no == tag;                                           // 같은 단서가 잇달아 반대
  wire [7:0] up   = {1'b0, w} + 8'd8;                                          // 1/8
  wire [3:0] dn   = share[4:1];                                                // share/16 * 8/64
  always @(posedge clk)
    if (rst) begin v <= 0; nv <= 0; w <= 0; ev <= 0; by <= 0; no <= 0; end
    else if (fire && lit) begin
      if (v && hit) begin
        by <= tag;
        if (fresh_ok && by != tag) begin w <= up > 8'd64 ? 7'd64 : up[6:0]; if (!quiet) nv <= 0; end
      end else if (v) begin
        if (!echo) begin no <= tag; nv <= 1; if (w <= dn) begin v <= 0; nv <= 0; w <= 0; end else w <= w - dn; end
      end else if (take) begin v <= 1; nv <= 0; w <= 7'd8; ev <= a; by <= tag; end
    end else if (leak && v) begin if (w <= 7'd2) begin v <= 0; nv <= 0; w <= 0; end else w <= w - 7'd2; end
endmodule
