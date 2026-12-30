# Quartus에서 Tools > Tcl Scripts로 돌린다. 컴파일하고, 보드에 올리고(전원을 끄면 지워짐), 자극을 넣고 결과를 읽는다
set here [file dirname [file normalize [info script]]]; cd $here
set bin $::quartus(binpath); set log [open run.log w]; fconfigure $log -buffering line
proc sh {args} { global log; puts $log "> $args"; set r [catch {exec {*}$args 2>@1} o]; puts $log $o; puts $log "= $r"; return $r }
if {![file exists output_files/q3.sof] || [file mtime core.v]>[file mtime output_files/q3.sof] || [file mtime top.v]>[file mtime output_files/q3.sof]} { set r [sh ${bin}quartus_sh --flow compile q3] } else { set r 0 }
if {$r==0} { sh ${bin}jtagconfig; if {[sh ${bin}quartus_stp -t board.tcl]==0} { puts $log DONE } else { puts $log FAILED } } else { puts $log FAILED }
close $log
