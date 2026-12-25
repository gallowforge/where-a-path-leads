use strict; use warnings; use Cwd ();
my %f = ("Cwd::realpath" => \&Cwd::realpath, "Cwd::fast_abs_path" => \&Cwd::fast_abs_path);
my $f = $f{$ARGV[0]} or die; my $start = $ARGV[2]; my $i = 0;
$| = 1;
open(my $in, "<", $ARGV[1]) or die;
while (my $p = <$in>) {
    chomp $p;
    if ($i >= $start) {
        my $r = eval { local $SIG{__WARN__} = sub {}; $f->($p) };
        my $why = $@ ? "died" : "$!";
        print defined $r && length $r ? "$i\tO\t$r\n" : "$i\tE\t$why\n";
    }
    $i++;
}
