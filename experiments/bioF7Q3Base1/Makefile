CXX := g++
CXXFLAGS := -std=c++17 -O3 -march=native -ffast-math
all: run follow replay
run: run.cpp model.hpp tasks.hpp probe.hpp
	$(CXX) $(CXXFLAGS) run.cpp -o run
follow: follow.cpp model.hpp tasks.hpp probe.hpp observer.hpp
	$(CXX) $(CXXFLAGS) follow.cpp -o follow
replay: replay.cpp model.hpp tasks.hpp probe.hpp
	$(CXX) $(CXXFLAGS) replay.cpp -o replay
check:
	python3 audit.py
.PHONY: all check
