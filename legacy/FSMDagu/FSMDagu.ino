
#include <FiniteStateMachine.h>
#include "IrSense.h"
#include "DualVNH5019MotorShield.h"

DualVNH5019MotorShield md;
IrSense irs;

void stopIfFault()
{
  if (md.getM1Fault())
  {
    Serial.println("M1 fault");
    while(1);
  }
  if (md.getM2Fault())
  {
    Serial.println("M2 fault");
    while(1);
  }
}

void retArea()
{
  int totArea = 0;
  int lengTs = irs.tsLength;
  int WidthTs = irs.tsWdth;
  lengIn = ((lengTS * 72.5)+ 6);
  widthIn = ((widthTS * 72.5)+ 6);
  totArea = lengIn() * widthIn();
  println "your area is: " + totArea();
  while (1);
}
 
const byte NUMBER_OF_STATES = 5;
 
//initialize states
State leng = State(leng);
State width = State(width);
State turnRight = State(moveRight);
State turnLeft = State(moveLeft);
State area = state(retArea);
 
FSM StateMachine = FSM(On);     
 
void setup()
 
void loop()
{
  if (irs.sense0 = 1, irs.sense1 = 0 || irs.sense2 = 0)
  {
   
    if (irs.change())
   {
    irs.changes = % NUMBER_OF_STATES;
    switch (irs.changes){
      case 0: leng(); break;
      case 1: width(); break;
      case 2: turnRight(); break;
      case 3: trunLeft(); break;
      case 4: area(); break;
    }
  }
  StateMachine.update();
}
 

void leng(){ md.forward(100,500); }
void width(){ md.forward(100,500); }
void moveRight(){ md.right(100,-100,500); }
void moveLeft(){ md.left(-100,100,500); }
void area(){ retArea(); }

