// Executes the real sketch with fake time, serial I/O and motor hardware.
#include <iomanip>
#include <iostream>
#include <sstream>
#include "Arduino.h"
uint32_t fakeMillis = 0;
FakeSerial Serial, Serial1;
#include "../../firmware/WildThumper/WildThumper.ino"
int main() {
  setup();
  std::string line;
  while (std::getline(std::cin, line)) {
    std::istringstream input(line);
    unsigned long now;
    int fault1, fault2, capacity;
    std::string bytes;
    input >> now >> fault1 >> fault2 >> capacity >> bytes;
    fakeMillis = uint32_t(now);
    motors.fault1 = fault1;
    motors.fault2 = fault2;
    ROBOT_LINK.capacity = capacity;
    if (bytes != "-") {
      for (size_t i = 0; i < bytes.size(); i += 2) {
        ROBOT_LINK.incoming.push_back(std::stoul(bytes.substr(i, 2), nullptr, 16));
      }
    }
    loop();
    std::cout << armed << ' ' << faultLatched << ' ' << leftApplied << ' '
              << rightApplied << ' ' << motors.m1 << ' ' << motors.m2 << ' ';
    if (ROBOT_LINK.outgoing.empty()) std::cout << '-';
    for (uint8_t value : ROBOT_LINK.outgoing) {
      std::cout << std::hex << std::setw(2) << std::setfill('0') << int(value);
    }
    std::cout << std::dec << '\n';
    ROBOT_LINK.outgoing.clear();
  }
}
