#include "DualVNH5019MotorShieldMega.h"

DualVNH5019MotorShield md;
int vel = 0;
int cDelay = 0;
char dataIn = 'F';

void stopIfFault()
{
  if (md.getM1Fault())
  {
    Serial1.println("M1 fault\n");
    while(1);
  }
  if (md.getM2Fault())
  {
    Serial1.println("M2 fault\n");
    while(1);
  }
}

void spin()   //Spin In Place
{
  md.setSpeeds(vel,vel);
  {
    stopIfFault();
    {
      Serial1.print("Spin!Spin!Spin!\n");
    }
  delay (cDelay);
  md.setSpeeds(0,0);
  }
}

void forward()   //Move forward
{
  md.setSpeeds(-vel,vel);
  {
    stopIfFault();
    {
      Serial1.print("Forward\n");
    }
  delay (cDelay);
  md.setSpeeds(0,0);
  }
}
void backward()   //Move Back
{
  md.setSpeeds(vel,-vel);
  {
    stopIfFault();
    {
      Serial1.print("Backward\n");
    }
  delay (cDelay);
  md.setSpeeds(0,0);
  }
}

void left()   //Move Left
{
  md.setSpeeds(vel/2,vel);
  {
    stopIfFault();
    {
      Serial1.print("Left\n");
    }
  delay (cDelay);
  md.setSpeeds(0,0);
  }
}

void right()   //Move right
{
  md.setSpeeds(-vel,-vel/2);
  {
    stopIfFault();
    {
      Serial1.print("Right\n");
    }
  delay (cDelay);
  md.setSpeeds(0,0);
  }
}

void setup()
{
  Serial1.begin(19200);
  Serial1.println("Dual VNH5019 Motor Shield");
  md.init();
}

void loop()
{
vel = 400;
cDelay = 250;
  {
if (Serial1.available() > 0) 
    {
      dataIn = Serial1.read();
       { 
        if(dataIn == 'W')
          {
            forward();
            md.setSpeeds(0,0);
          }
        else if(dataIn == 'A')
          {
            left();
            md.setSpeeds(0,0);
          }
        else if(dataIn == 'D')
          {
            right();
            md.setSpeeds(0,0);
          }
        else if(dataIn == 'X')
          {
            backward();
            md.setSpeeds(0,0);
          }
        else if(dataIn == 'w')
          {
            forward();
            md.setSpeeds(0,0);
          }
        else if(dataIn == 'a')
          {
            left();
            md.setSpeeds(0,0);
          }
        else if(dataIn == 'd')
          {
            right();
            md.setSpeeds(0,0);
          }
         else if(dataIn == 'x')
          {
            backward();
            md.setSpeeds(0,0);
          }
         else if(dataIn == 'F')
          {
            md.setSpeeds(0,0);
          }
         else if(dataIn == 'f')
          {
          md.setSpeeds(0,0);
          }
         else if(dataIn == 'S')
          {
           spin();
           md.setSpeeds(0,0);
          }
         else if(dataIn == 's')
          {
           spin();
           md.setSpeeds(0,0);
          }
       }
    }  
  }
}
 
