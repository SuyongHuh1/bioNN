// DE10-Nano에 올리는 껍데기. 자극과 결과는 JTAG(USB-Blaster)로 드나든다
module top (input wire FPGA_CLK1_50, output wire [7:0] LED);
  wire clk = FPGA_CLK1_50; wire [1:0] src; reg [1:0] s0, s1; always @(posedge clk) begin s0<=src; s1<=s0; end
  wire [16:0] sa; wire [31:0] sq, rd, dd, cycles, beats, fires; wire rw, dw, done; wire [13:0] ra; wire [11:0] da;
  core c (.clk(clk),.rst(s1[0]),.go(s1[1]),.sa(sa),.sq(sq),.rw(rw),.ra(ra),.rd(rd),.dw(dw),.da(da),.dd(dd),.done(done),.cycles(cycles),.beats(beats),.fires(fires));
  mem #(.W(17),.N(98304),.ID("STIM")) m0 (.clk(clk),.a(sa),.we(1'b0),.d(32'd0),.q(sq));
  mem #(.W(14),.N(16384),.ID("BEAT")) m1 (.clk(clk),.a(ra),.we(rw),.d(rd),.q());
  mem #(.W(12),.N(4096),.ID("LAST"))  m2 (.clk(clk),.a(da),.we(dw),.d(dd),.q());
  altsource_probe #(.sld_auto_instance_index("YES"),.instance_id("CTRL"),.probe_width(97),.source_width(2),.source_initial_value("1"),.enable_metastability("NO")) p (.probe({done,cycles,beats,fires}),.source(src));
  assign LED = {done, s1[1], beats[13:8]};
endmodule
module mem #(parameter W=12, N=4096, ID="NONE") (input wire clk, we, input wire [W-1:0] a, input wire [31:0] d, output wire [31:0] q);
  altsyncram #(.operation_mode("SINGLE_PORT"),.width_a(32),.widthad_a(W),.numwords_a(N),.outdata_reg_a("CLOCK0"),.lpm_type("altsyncram"),.lpm_hint({"ENABLE_RUNTIME_MOD=YES,INSTANCE_NAME=",ID}),.ram_block_type("M10K"),.intended_device_family("Cyclone V"),.power_up_uninitialized("FALSE"),.read_during_write_mode_port_a("NEW_DATA_NO_NBE_READ"),.width_byteena_a(1),.clock_enable_input_a("BYPASS"),.clock_enable_output_a("BYPASS"))
    r (.clock0(clk),.address_a(a),.data_a(d),.wren_a(we),.q_a(q),.aclr0(1'b0),.aclr1(1'b0),.address_b(1'b1),.addressstall_a(1'b0),.addressstall_b(1'b0),.byteena_a(1'b1),.byteena_b(1'b1),.clock1(1'b1),.clocken0(1'b1),.clocken1(1'b1),.clocken2(1'b1),.clocken3(1'b1),.data_b(1'b1),.eccstatus(),.q_b(),.rden_a(1'b1),.rden_b(1'b1),.wren_b(1'b0));
endmodule
