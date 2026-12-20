set -eu
Y=${YOSYS:-yowasp-yosys}
"$Y" -p "read_verilog judge.v banks.v; prep -top check -flatten; sat -verify -prove bad 0" > proof.log
for top in judge shared dedicated; do
"$Y" -p "read_verilog judge.v banks.v; synth -top $top -flatten; stat; ltp" > $top.log
done
"$Y" -p "read_verilog confirm.v; prep -top check16 -flatten; sat -verify -prove bad 0" > proof16.log
for top in confirm private16 common16; do
"$Y" -p "read_verilog confirm.v; synth -top $top -flatten; stat; ltp" > $top.log
done
"$Y" -p "read_verilog confirm.v; prep -top testpulse -flatten; sat -verify -prove bad 0" > pulseproof.log
"$Y" -p "read_verilog confirm.v; synth -top pulse16 -flatten; stat; ltp" > pulse16.log
