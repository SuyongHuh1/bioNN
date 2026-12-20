// One combinational slice, external state. y is one lane of the sensory population.
module judge(input wire s, f, y, valid, output wire sn, fn);
assign sn = valid ? ((s & f) | (s & y) | (f & y)) : s;
assign fn = valid ? y : f;
endmodule
