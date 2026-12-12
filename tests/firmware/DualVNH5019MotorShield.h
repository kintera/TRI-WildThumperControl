#pragma once
struct DualVNH5019MotorShield {
  int m1 = 0, m2 = 0;
  bool fault1 = false, fault2 = false;
  DualVNH5019MotorShield() = default;
  DualVNH5019MotorShield(unsigned char, unsigned char, unsigned char,
                        unsigned char, unsigned char, unsigned char,
                        unsigned char, unsigned char, unsigned char,
                        unsigned char) {}
  void init() {}
  void setSpeeds(int first, int second) { m1 = first; m2 = second; }
  unsigned char getM1Fault() { return fault1; }
  unsigned char getM2Fault() { return fault2; }
};
