# 보드와 주고받는다: quartus_stp -t board.tcl
package require ::quartus::insystem_memory_edit; package require ::quartus::insystem_source_probe
set hw [lindex [get_hardware_names] 0]; set dev ""; foreach d [get_device_names -hardware_name $hw] { if {[string match "*5CSE*" $d] || [string match "@2*" $d]} { set dev $d } }
puts "보드: $hw / $dev"; if {$dev eq ""} { error "FPGA가 보이지 않는다" }
if {[catch {exec $::quartus(binpath)quartus_pgm -c $hw -m jtag -o "p;output_files/q3.sof@[string index $dev 1]" 2>@1} o]} { puts $o; error "올리지 못했다" }; puts $o; after 500
proc ctrl {v} { global hw dev; start_insystem_source_probe -hardware_name $hw -device_name $dev; write_source_data -instance_index 0 -value $v; end_insystem_source_probe }
proc look {} { global hw dev; start_insystem_source_probe -hardware_name $hw -device_name $dev; set r [read_probe_data -instance_index 0]; end_insystem_source_probe; return $r }
foreach m [lsort [glob stim*.mif]] { set k [string range $m 4 end-4]; ctrl 01; begin_memory_edit -hardware_name $hw -device_name $dev
  foreach i [get_editable_mem_instances -hardware_name $hw -device_name $dev] { set id([lindex $i 5]) [lindex $i 0] }
  if {$k eq "0"} { puts [get_editable_mem_instances -hardware_name $hw -device_name $dev] }
  update_content_to_memory_from_file -instance_index $id(STIM) -mem_file_path $m -mem_file_type mif; end_memory_edit
  ctrl 00; ctrl 10; set n 0; while {[string index [look] 0] ne "1" && $n<200} { after 100; incr n }
  puts "PROBE $k [look]"; begin_memory_edit -hardware_name $hw -device_name $dev
  save_content_from_memory_to_file -instance_index $id(BEAT) -mem_file_path beat$k.mif -mem_file_type mif; save_content_from_memory_to_file -instance_index $id(LAST) -mem_file_path last$k.mif -mem_file_type mif; end_memory_edit }
puts "끝"
