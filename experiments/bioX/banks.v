// A single bit per bank. Same bus and same writeback interface in both cases.
module dedicated(input [15:0] s,f,input [3:0] sel,input y,valid,output [15:0] sn,fn);
genvar i;
generate for(i=0;i<16;i=i+1) begin:g
judge u(s[i],f[i],y,valid && (sel==i),sn[i],fn[i]);
end endgenerate
endmodule
module shared(input [15:0] s,f,input [3:0] sel,input y,valid,output [15:0] sn,fn);
wire ns,nf;
judge u(s[sel],f[sel],y,valid,ns,nf);
genvar i;
generate for(i=0;i<16;i=i+1) begin:g
assign sn[i]=(sel==i)?ns:s[i];
assign fn[i]=(sel==i)?nf:f[i];
end endgenerate
endmodule
module check(input [15:0] s,f,input [3:0] sel,input y,valid,output bad);
wire [31:0] a,b;
dedicated d(s,f,sel,y,valid,a[31:16],a[15:0]);
shared h(s,f,sel,y,valid,b[31:16],b[15:0]);
assign bad=|(a^b);
endmodule
