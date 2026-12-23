set -eu
g++ -O3 -std=c++17 paint.cpp -o paint
./paint
for t in forest_face fur iris; do ffmpeg -y -loglevel error -i ${t}.ppm -q:v 1 -pix_fmt yuvj444p ${t}.jpg; done
