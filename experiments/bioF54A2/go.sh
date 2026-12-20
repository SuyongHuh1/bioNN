set -eu
sed -e "s/START/$2/g;s/COUNT/$3/g;s/PREFIX/$1/g;s/RATES/$4/g" test.cpp > "$1.cpp"
bash launch.sh "$1"
