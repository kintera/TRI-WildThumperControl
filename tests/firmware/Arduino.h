#pragma once
#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <deque>
#include <vector>
using std::min;
using std::max;
constexpr uint8_t A0 = 54, A1 = 55;
extern uint32_t fakeMillis;
inline uint32_t millis() { return fakeMillis; }
struct FakeSerial {
  std::deque<uint8_t> incoming;
  std::vector<uint8_t> outgoing;
  int capacity = 64;
  uint32_t baud = 0;
  void begin(uint32_t value) { baud = value; }
  int availableForWrite() { return capacity; }
  int available() { return incoming.size(); }
  int read() { int value = incoming.front(); incoming.pop_front(); return value; }
  size_t write(const uint8_t *data, size_t length) {
    outgoing.insert(outgoing.end(), data, data + length);
    return length;
  }
};
extern FakeSerial Serial, Serial1;
