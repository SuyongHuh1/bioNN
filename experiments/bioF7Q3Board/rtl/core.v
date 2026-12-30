// Q3의 세포 묶음. 세포 9개(3x3), 세포마다 말 16개(맥락 8 x 지연 2)와 묶임 32개. 접점마다 모듈 하나.
// 밖에서 오는 것은 단서의 울림(켜진 줄, 울리는 결과, 흔한 정도)과 쉼뿐이다. 누가 먼저 차는지, 무엇을 굳히고 깎는지, 누구와 묶이는지는 여기서 정해진다.

// 세포의 말 하나. 제 줄, 제 세포, 제 상태만 본다
module word (
  input  wire        clk, clear, leak,
  // 제 맥락 줄에서 (제 지연의 것만)
  input  wire        lit, live, quiet, e_on,
  input  wire [5:0]  on3,  input wire [23:0] lab3,  input wire [53:0] q3,  input wire [3:0] e_lab, tag,
  // 제 세포에서
  input  wire        wake, fire, fresh_ok, yes, room,          // yes: 이 줄에서 맞는 말이 있나.  room: 빈 말을 채워도 되나
  input  wire [4:0]  share,
  output wire        v_o, hit, other,
  output wire [6:0]  w_o,
  output wire [8:0]  q_o,
  output wire [20:0] entry
);
  reg v, nv; reg [6:0] w; reg [3:0] ev, by, no;
  wire [5:0] m; genvar i; generate for (i=0;i<6;i=i+1) begin : mt assign m[i] = on3[i] && lab3[4*i+:4]==ev; end endgenerate      // 한 줄에서 한꺼번에 울릴 수 있는 결과는 지연마다 여섯까지
  assign hit = v && lit && |m;  assign v_o = v;  assign w_o = w;  assign other = by != tag;
  assign q_o = m[0]?q3[8:0] : m[1]?q3[17:9] : m[2]?q3[26:18] : m[3]?q3[35:27] : m[4]?q3[44:36] : q3[53:45];
  assign entry = v ? {nv ? no : 4'd0, nv, by, ev, w, 1'b1} : 21'd0;
  wire       can = lit && live && e_on,  echo = nv && no == tag;
  wire [7:0] up  = {1'b0,w} + 8'd8;
  wire [4:0] s   = (!yes || |on3) ? share : 5'd4;               // 같은 줄의 다른 지연이 맞았고 이 지연은 조용했으면 1/4만 깎는다
  wire [3:0] dn  = s[4:1];
  always @(posedge clk)
    if (clear) begin v<=0; nv<=0; w<=0; ev<=0; by<=0; no<=0; end
    else if (wake) begin v<=can; nv<=0; w<=can?7'd8:7'd0; ev<=e_lab; by<=tag; no<=0; end
    else if (fire && lit) begin
      if (hit) begin by<=tag; if (fresh_ok && other) begin w <= up>8'd64 ? 7'd64 : up[6:0]; if (!quiet) nv<=0; end end
      else if (v) begin
        if (!echo) begin
          if (w <= {3'd0,dn}) begin v<=can&&yes; nv<=0; w<=can&&yes?7'd8:7'd0; ev<=e_lab; by<=tag; end
          else begin w <= w-{3'd0,dn}; no<=tag; nv<=1; end
        end
      end else if (can && room) begin v<=1; nv<=0; w<=7'd8; ev<=e_lab; by<=tag; end
    end
    else if (leak && v) begin if (w<=7'd2) begin v<=0; nv<=0; w<=0; end else w<=w-7'd2; end
endmodule

// 세포와 단서의 묶임 하나
module tie_ (input wire clk, clear, we, input wire [6:0] d, output reg [6:0] h);
  always @(posedge clk) if (clear) h<=0; else if (we) h<=d;
endmodule

// 나머지를 버리는 나눗셈, 여섯 박자
module ratio (input wire clk, go, input wire [17:0] n, input wire [12:0] d, output reg [5:0] q);
  reg [18:0] r; reg [18:0] b; reg [2:0] k;
  wire ge = r >= b;
  always @(posedge clk) if (go) begin r<={1'b0,n}; b<={1'b0,d,5'd0}; q<=0; k<=6; end else if (k!=0) begin k<=k-3'd1; q<={q[4:0],ge}; if (ge) r<=r-b; b<=b>>1; end
endmodule

module cell_ #(parameter FIRST=0) (           // FIRST: 처음부터 깨어 있는 한 세포
  input  wire        clk, rst,
  // 줄 여덟
  input  wire [7:0]  lit, live, quiet,
  input  wire [39:0] call,  input wire [71:0] p,
  input  wire [15:0] e_on,  input wire [63:0] e_lab,
  input  wire [95:0] on3,   input wire [383:0] lab3,  input wire [863:0] q3,
  input  wire [4:0]  cue,
  // 이웃과 자리
  input  wire        near_on, geo,
  // 때
  input  wire        start, tick, meet, div, act, fin, leak1, leak2,
  output wire        due, going,
  output wire [7:0]  mine, heard,
  output reg         on, fired,
  // 들여다보기
  input  wire [4:0]  peek,  output reg [20:0] pw,  output reg [6:0] pt
);
  wire [15:0] v, hit, other; wire [111:0] w; wire [143:0] q; wire [335:0] ent;
  reg cand, done; reg [1:0] wait_; reg [13:0] V; reg [11:0] I;
  reg [7:0] yes, full, oth; reg [55:0] ws; reg [71:0] qs;
  wire [3:0] tag;                                               // 단서의 꼬리표(4비트)
  wire wake = act && !on && going, hitit = act && on && going;
  wire [4:0] share; wire [5:0] sq, jq; reg [3:0] nfresh;
  genvar g, d;
  generate for (g=0; g<8; g=g+1) begin : ctx
    for (d=0; d<2; d=d+1) begin : dl
      localparam k = 2*g+d;
      word u (.clk(clk), .clear(rst), .leak(leak1&&on), .lit(lit[g]), .live(live[g]), .quiet(quiet[g]), .e_on(e_on[k]), .on3(on3[6*k+:6]), .lab3(lab3[24*k+:24]), .q3(q3[54*k+:54]), .e_lab(e_lab[4*k+:4]), .tag(tag),
        .wake(wake), .fire(hitit), .fresh_ok(nfresh>=2), .yes(yes[g]), .room(!full[g]||yes[g]), .share(share), .v_o(v[k]), .hit(hit[k]), .other(other[k]), .w_o(w[7*k+:7]), .q_o(q[9*k+:9]), .entry(ent[21*k+:21]));
    end
    wire s1 = hit[2*g+1] && (!hit[2*g] || w[7*(2*g+1)+:7] > w[14*g+:7]);
    always @(posedge clk) begin yes[g] <= on && (hit[2*g]||hit[2*g+1]); full[g] <= on && lit[g] && (v[2*g]||v[2*g+1]); oth[g] <= s1?other[2*g+1]:other[2*g]; ws[7*g+:7] <= s1?w[7*(2*g+1)+:7]:w[14*g+:7]; qs[9*g+:9] <= s1?q[9*(2*g+1)+:9]:q[18*g+:9]; end
  end endgenerate
  tagof t (.a(cue), .t(tag));
  // 흐르는 전류: 켜진 세포는 맞는 말의 세기, 잠든 세포는 부르는 소리
  reg [16:0] pr [0:7]; reg [19:0] sum; reg on1; integer i, i2;
  always @(posedge clk) begin
    for (i2=0;i2<8;i2=i2+1) pr[i2] <= (lit[i2]&&live[i2]&&(!on||yes[i2])) ? (9'd256-p[9*i2+:9]) * (on ? ws[7*i2+:7] : {2'd0,call[5*i2+:5]}) : 17'd0;
    sum <= ((pr[0]+pr[1])+(pr[2]+pr[3]))+((pr[4]+pr[5])+(pr[6]+pr[7])); on1 <= on;
    I <= on1 ? (sum+20'd32)>>6 : (sum+20'd128)>>8;
  end
  // 세기
  reg [3:0] nnow, nhit, nmiss, ncall; reg [11:0] luck; reg [3:0] a0,a1,a2,a3,a4; reg [11:0] a5;
  always @* begin a0=0;a1=0;a2=0;a3=0;a4=0;a5=0; for (i=0;i<8;i=i+1) begin a0=a0+(yes[i]&&oth[i]); a1=a1+(yes[i]&&live[i]); a2=a2+yes[i]; a3=a3+(full[i]&&!yes[i]); a4=a4+(lit[i]&&live[i]&&call[5*i+:5]!=0); a5=a5+(yes[i]?qs[9*i+:9]:full[i]?p[9*i+:9]:9'd0); end end
  always @(posedge clk) begin nfresh<=a0; nnow<=a1; nhit<=a2; nmiss<=a3; ncall<=a4; luck<=a5; end
  assign going = cand && (on ? nnow!=0 : ncall>=2);
  genvar z; generate for (z=0;z<8;z=z+1) begin : mn assign mine[z] = lit[z]&&live[z]&&(on?yes[z]:call[5*z+:5]!=0); assign heard[z] = on&&yes[z]&&live[z]&&oth[z]; end endgenerate
  // 몫 둘: 깎는 몫(거든 줄 / 어긋난 줄), 묶이는 몫(맞은 것에서 흔함을 뺀 것과 어긋난 것)
  reg signed [14:0] HH, D, N; reg [18:0] jn; reg [17:0] sn; reg [12:0] jd, sd;
  wire signed [19:0] D20 = D, N20 = N;
  wire [3:0] m1 = nmiss==0 ? 4'd1 : nmiss;
  always @(posedge clk) begin
    HH <= $signed({2'd0,nhit,9'd0}) - $signed({2'd0,luck,1'b0});
    D  <= (HH + $signed({3'd0,nmiss,8'd0}) < 15'sd256) ? 15'sd256 : HH + $signed({3'd0,nmiss,8'd0});
    N  <= HH - $signed({3'd0,nmiss,8'd0});
    jn <= (N < -D) ? D20 : D20*33 + N20*32;  jd <= D[12:0];          // (33D+32N) / 2D
    sn <= nnow>=m1 ? 18'd0 : {nnow,5'd0}+m1;            sd <= {8'd0,m1,1'b0};
  end
  // jn은 18비트에 담기고 분모 2D는 14비트다. 한 자리 내려 담는다: (n/2D) = ((n>>1)/D), 반 자리는 답을 바꾸지 않는다
  ratio r1 (.clk(clk), .go(div), .n(jn>>1), .d(jd), .q(jq));
  ratio r2 (.clk(clk), .go(div), .n(sn), .d(sd), .q(sq));
  assign share = nnow>=m1 ? 5'd16 : sq[4:0];
  // 묶임
  wire [223:0] h; wire [31:0] has; reg [6:0] hn; reg hw; wire [6:0] hA [0:31]; wire [6:0] hc = hA[cue];
  wire signed [6:0]  j  = wake ? 7'sd16 : $signed({1'b0,jq}) - 7'sd16;
  wire signed [11:0] dj = (j*12'sd13 + 12'sd8) >>> 4;
  wire signed [11:0] df = |yes ? -12'sd13 : -$signed({8'd0,nmiss})*12'sd13;
  wire signed [11:0] nx = $signed({5'd0,hc}) + (fin ? df : dj);
  wire       hset = (act && going) || (fin && hc!=0 && !fired);
  wire [6:0] hval = nx<=0 ? 7'd0 : nx>12'sd64 ? 7'd64 : nx[6:0];
  wire       sleep = leak2 && on && !(|v);
  generate for (g=0; g<32; g=g+1) begin : ti tie_ u (.clk(clk), .clear(rst||sleep), .we(hset&&cue==g), .d(hval), .h(h[7*g+:7])); assign hA[g]=h[7*g+:7]; assign has[g] = h[7*g+:7]!=0 && cue!=g; end endgenerate
  assign due = wait_==2'd1;
  always @(posedge clk)
    if (rst) begin on<=FIRST; cand<=0; done<=0; fired<=0; wait_<=0; V<=0; end
    else begin
      if (sleep) on<=0; else if (hset) on <= hval!=0 || |has;
      if (start) begin cand <= (geo||hc!=0) && (on||near_on); V<=0; done<=0; fired<=0; wait_<=0; end
      else begin
        if (tick) begin if (cand && !done && !V[13]) V<=V+I; end
        if (meet) begin if (cand && !done && I!=0 && V[13]) begin done<=1; wait_<=2'd2; end else if (wait_>1) wait_<=wait_-2'd1; end
        if (act) begin wait_<=0; if (going) fired<=1; end
      end
    end
  always @(posedge clk) begin pw <= on ? entA[peek[3:0]] : 21'd0; pt <= hA[peek]; end
  wire [20:0] entA [0:15]; generate for (g=0;g<16;g=g+1) begin : ea assign entA[g]=ent[21*g+:21]; end endgenerate
endmodule

module tagof (input wire [4:0] a, output reg [3:0] t);
`include "tag.vh"
endmodule

module core (
  input  wire        clk, rst, go,
  output reg  [16:0] sa,  input wire [31:0] sq,          // 자극 (읽는 데 두 박자)
  output reg         rw,  output reg [13:0] ra,  output reg [31:0] rd,      // 울림마다 상태의 요약
  output reg         dw,  output reg [11:0] da,  output reg [31:0] dd,      // 삶이 끝날 때의 상태 전체
  output reg         done, output reg [31:0] cycles, beats, fires
);
  localparam IDLE=0,GET=1,GOT=2,LINE=3,LAB=4,START=5,SET=6,TICK=7,ANS=8,DIV=9,ACT=10,MEET=11,FIN=12,SCAN=13,PUT=14,LEAK=15,LEAK2=16,DUMP=17,NEXT=18,ACT2=19;
  reg [4:0] s, back; reg [4:0] w; reg [2:0] rdw;
  reg [7:0] lit, live, quiet; reg [39:0] call; reg [71:0] p; reg [15:0] e_on; reg [63:0] e_lab; reg [95:0] on3; reg [383:0] lab3; reg [863:0] q3;
  reg [4:0] cue; reg [8:0] geo; reg [3:0] nl; reg [2:0] g, c0, c1; reg [3:0] nb; reg [8:0] t; reg wipe;
  wire [8:0] on, fired, due, going; wire [71:0] mine, heard; reg [7:0] hd; wire [188:0] pw; wire [62:0] pt;
  reg start,tick,meet,div,act,fin,leak1,leak2; reg [8:0] sel; reg [31:0] dig; reg [8:0] n, n1, n2; reg dumping;
  wire [3:0] k4 = {g,sq[0]}; integer y, yy; wire [2:0] c_ = sq[0]?c1:c0;
  wire [8:0] first = due & (~due+9'd1);
  wire [8:0] nr;
  genvar i;
  generate for (i=0;i<9;i=i+1) begin : c
    localparam X=i%3, Y=i/3;
    wire [8:0] nm; genvar k; for (k=0;k<9;k=k+1) begin : ng assign nm[k] = on[k] && k!=i && (k%3-X<=1) && (X-k%3<=1) && (k/3-Y<=1) && (Y-k/3<=1); end
    assign nr[i] = |nm || i==4;
    cell_ #(.FIRST(i==4)) u (.clk(clk),.rst(rst||wipe),.lit(lit),.live(live),.quiet(quiet),.call(call),.p(p),.e_on(e_on),.e_lab(e_lab),.on3(on3),.lab3(lab3),.q3(q3),.cue(cue),.near_on(nr[i]),.geo(geo[i]),
      .start(start),.tick(tick),.meet(meet),.div(div&&sel[i]),.act(act&&sel[i]),.fin(fin),.leak1(leak1),.leak2(leak2),.due(due[i]),.going(going[i]),.mine(mine[8*i+:8]),.heard(heard[8*i+:8]),.on(on[i]),.fired(fired[i]),
      .peek(n[4:0]),.pw(pw[21*i+:21]),.pt(pt[7*i+:7]));
  end endgenerate
  reg [7:0] mm, hh; integer x; always @* begin mm=0; hh=0; for (x=0;x<9;x=x+1) if (sel[x]) begin mm=mm|mine[8*x+:8]; hh=hh|heard[8*x+:8]; end end
  // 들여다볼 차례: 말 144개(세포, 맥락, 지연), 묶임 288개(세포, 단서)
  reg [3:0] ci, c_1; reg wt, wt1, v1; reg [31:0] en; reg v2; reg fine; reg isn;
  wire [20:0] pwA [0:15]; wire [6:0] ptA [0:15];
  generate for (i=0;i<16;i=i+1) begin : pk if (i<9) begin : a assign pwA[i]=pw[21*i+:21]; assign ptA[i]=pt[7*i+:7]; end else begin : b assign pwA[i]=0; assign ptA[i]=0; end end endgenerate
  wire last = wt ? n[4:0]==5'd31 : n[4:0]==5'd15;
  always @(posedge clk) begin
    {start,tick,meet,div,act,fin,leak1,leak2,rw,dw,wipe} <= 0;
    if (rst) begin s<=IDLE; done<=0; sa<=0; ra<=0; da<=0; cycles<=0; beats<=0; fires<=0; lit<=0; live<=0; sel<=0; end
    else begin
      if (s!=IDLE && s!=GET && s!=GOT && s!=LINE && s!=LAB && s!=SCAN && s!=PUT && s!=NEXT) cycles<=cycles+1;
      if (rw) ra<=ra+1;  if (dw) da<=da+1;
      case (s)
        IDLE: if (go && !done) begin back<=GOT; s<=GET; rdw<=0; end
        GET:  begin rdw<=rdw+1; if (rdw==2) begin s<=back; end end                     // 메모리가 답할 때까지
        GOT:  begin sa<=sa+1; rdw<=0; lit<=0; live<=0; e_on<=0; on3<=0; hd<=0;
                case (sq[31:29])
                  3'd1: begin cue<=sq[4:0]; geo<=sq[13:5]; nl<=sq[17:14]; isn<=0; back<=LINE; s<= sq[17:14]==0 ? START : GET; end
                  3'd2: begin isn<=1; leak1<=1; s<=LEAK; end
                  3'd3: begin wipe<=1; s<=NEXT; end
                  3'd4: begin dumping<=1; dig<=0; s<=SCAN; n<=0; ci<=0; wt<=0; v1<=0; v2<=0; fine<=0; end
                  default: begin done<=1; s<=IDLE; end
                endcase end
        LINE: begin sa<=sa+1; rdw<=0; s<=GET; back<=LAB; g<=sq[2:0]; lit[sq[2:0]]<=1; live[sq[2:0]]<=1; quiet[sq[2:0]]<=sq[3]; for (y=0;y<8;y=y+1) if (sq[2:0]==y) begin call[5*y+:5]<=sq[8:4]; p[9*y+:9]<=sq[17:9]; end nb<=sq[21:18]; nl<=nl-1; c0<=0; c1<=0; end
        LAB:  begin sa<=sa+1; rdw<=0; nb<=nb-1;
                if (sq[0]) c1<=c1+1; else c0<=c0+1;
                for (y=0;y<16;y=y+1) for (yy=0;yy<6;yy=yy+1) if (k4==y && c_==yy) begin on3[6*y+yy]<=1; lab3[24*y+4*yy+:4]<=sq[4:1]; q3[54*y+9*yy+:9]<=sq[13:5]; end      // 자리를 하나씩 풀어 쓴다. 곱한 자리로 쓰면 합성기가 큰 자리밀기로 만든다
                if (sq[14]) begin e_on[k4]<=1; for (y=0;y<16;y=y+1) if (k4==y) e_lab[4*y+:4]<=sq[4:1]; end
                if (nb==1) begin if (nl==0) s<=START; else begin back<=LINE; s<=GET; end end else s<=GET; end
        START: begin start<=1; t<=0; beats<=beats+1; w<=8; back<=TICK; s<=SET; end
        SET:  begin w<=w-1; if (w==0) s<=back; end                                     // 전류가 자리 잡을 때까지
        TICK: begin tick<=1; t<=t+1; w<=0; back<=ANS; s<=SET; end
        ANS:  if (|due) begin sel<=first; w<=5; back<=DIV; s<=SET; end else if (t==9'd384) s<=FIN; else begin meet<=1; w<=0; back<=TICK; s<=SET; end
        DIV:  begin div<=1; w<=7; back<=ACT; s<=SET; end
        ACT:  begin act<=1; s<=ACT2; end
        ACT2: begin if (|(going&sel)) begin live<=live&~mm; hd<=hd|hh; fires<=fires+1; end w<=8; back<=ANS; s<=SET; end
        FIN:  begin fin<=1; w<=2; back<=SCAN; s<=SET; dumping<=0; n<=0; ci<=0; wt<=0; v1<=0; v2<=0; fine<=0; end
        LEAK: begin leak2<=1; w<=2; back<=SCAN; s<=SET; lit<=0; dumping<=0; n<=0; ci<=0; wt<=0; v1<=0; v2<=0; fine<=0; end
        SCAN: begin
                v1<=!fine; c_1<=ci; wt1<=wt; en <= wt1 ? {25'd0,ptA[c_1]} : {11'd0,pwA[c_1]}; v2<=v1;
                if (!fine) begin if (last) begin n<=0; if (ci==8) begin ci<=0; if (wt) fine<=1; else wt<=1; end else ci<=ci+1; end else n<=n+1; end
                if (n==0&&ci==0&&!wt&&!fine) dig<={6'd0,on,hd,isn?9'd0:fired}; else if (v2) begin dig<=({dig[26:0],dig[31:27]}+en)^32'h9E3779B9; end
                if (v2 && dumping) begin dw<=1; dd<=en; end
                if (fine && !v1 && !v2) s<=dumping?NEXT:PUT; end
        PUT:  begin rw<=1; rd<=dig; s<=NEXT; end
        NEXT: begin back<=GOT; rdw<=0; s<=GET; end
      endcase
    end
  end
endmodule
