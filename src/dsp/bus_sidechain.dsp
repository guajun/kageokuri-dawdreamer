import("stdfaust.lib");

sc = hslider("sc", 1.0, 0.0, 2.0, 0.001) : si.smooth(ba.tau2pole(0.003));
process = *(sc), *(sc);
