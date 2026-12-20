// Result identity encoded as 4 bits. Initialize both fields on first demonstration.
module confirm(input [3:0] s,f,y,input valid,output [3:0] sn,fn);
assign sn=valid && (f==y) ? y : s;
assign fn=valid ? y : f;
endmodule
module private16(input [63:0] s,f,input [3:0] sel,y,input valid,output [63:0] sn,fn);
genvar i;
generate for(i=0;i<16;i=i+1) begin:g
confirm u(s[4*i+:4],f[4*i+:4],y,valid && (sel==i),sn[4*i+:4],fn[4*i+:4]);
end endgenerate
endmodule
module common16(input [63:0] s,f,input [3:0] sel,y,input valid,output [63:0] sn,fn);
wire [3:0] ns,nf;
confirm u(s[4*sel+:4],f[4*sel+:4],y,valid,ns,nf);
genvar i;
generate for(i=0;i<16;i=i+1) begin:g
assign sn[4*i+:4]=(sel==i)?ns:s[4*i+:4];
assign fn[4*i+:4]=(sel==i)?nf:f[4*i+:4];
end endgenerate
endmodule
module check16(input [63:0] s,f,input [3:0] sel,y,input valid,output bad);
wire [127:0] a,b;
private16 p(s,f,sel,y,valid,a[127:64],a[63:0]);
common16 h(s,f,sel,y,valid,b[127:64],b[63:0]);
assign bad=|(a^b);
endmodule
// Only the comparison crosses banks. Stabilized values never leave the bank.
module pulse16(input [63:0] s,f,input [3:0] sel,y,input valid,output [63:0] sn,fn);
wire pulse=valid && (f[4*sel+:4]==y);
genvar i;
generate for(i=0;i<16;i=i+1) begin:g
assign sn[4*i+:4]=(sel==i && pulse)?y:s[4*i+:4];
assign fn[4*i+:4]=(sel==i && valid)?y:f[4*i+:4];
end endgenerate
endmodule
module testpulse(input [63:0] s,f,input [3:0] sel,y,input valid,output bad);
wire [127:0] a,b;
private16 p(s,f,sel,y,valid,a[127:64],a[63:0]);
pulse16 h(s,f,sel,y,valid,b[127:64],b[63:0]);
assign bad=|(a^b);
endmodule
