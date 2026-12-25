require "pathname"
f = { "File.expand_path" => ->(p) { File.expand_path(p) },
      "Pathname#cleanpath" => ->(p) { Pathname.new(p).cleanpath.to_s },
      "File.realpath" => ->(p) { File.realpath(p) },
      "File.realdirpath" => ->(p) { File.realdirpath(p) } }.fetch(ARGV[0])
$stdout.sync = true
File.readlines(ARGV[1], chomp: true).each_with_index do |p, i|
  next if i < ARGV[2].to_i
  begin
    $stdout.write("#{i}\tO\t#{f.call(p)}\n")
  rescue SystemCallError => e
    $stdout.write("#{i}\tE\t#{e.class}\n")
  end
end
