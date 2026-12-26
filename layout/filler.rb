# runs the three official PDK fill macros on the open layout, without loading the PCell library
%w[ActGatP Metal TopMetal].each { |a| RBA::Macro.new("#{ENV['PDK_ROOT']}/ihp-sg13g2/libs.tech/klayout/tech/macros/sg13g2_filler_#{a}.lym").run }
RBA::CellView.active.layout.write($output_file)
