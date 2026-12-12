#define Speed0 0
#define Speed1 80
#define Speed2 160
#define Speed3 240
#define Speed4 320
#define Speed5 400
#define Speed1N -80
#define Speed2N -160
#define Speed3N -240
#define Speed4N -320
#define Speed5N -400

#include "DualVNH5019MotorShieldMega.h"

DualVNH5019MotorShield md;

//Subroutines
void stopIfFault()   //Fault check
{
  if (md.getM1Fault())
  {
    Serial1.println("M1 fault");
    while(1);
  }
  if (md.getM2Fault())
  {
    Serial1.println("M2 fault");
    while(1);
  }
}

void forward()   //Move forward
{
  for (int i = 0, x = 0; i >= -400, x <= 400; i--, x++)
  {
    md.setM1Speed(i);
    md.setM2Speed(x);
    stopIfFault();
    if (i%200 == 100)
    {
      Serial1.print("Forward");
      Serial1.print("M1 current: ");
      Serial1.println(md.getM1CurrentMilliamps());
      Serial1.print("M2 current: ");
      Serial1.println(md.getM2CurrentMilliamps());
    }
    delay(25);
  }
}

void back()   //move backwards
{
  for (int i = 0, x = 0; i <= 400, x >= -400; i++, x--)
  {
    md.setM1Speed(i);
    md.setM2Speed(x);
    stopIfFault();
    if (i%200 == 100)
    {
      Serial1.print("Backwards");
      Serial1.print("M1 current: ");
      Serial1.println(md.getM1CurrentMilliamps());
      Serial1.print("M2 current: ");
      Serial1.println(md.getM2CurrentMilliamps());
    }
    delay(25);
  }
}

void brake()   //Brake subroutine
{
  for (int i = -400, x = 400; i <= 0, x >= 0; i++, x--)
  {
    md.setM1Speed(i);
    md.setM2Speed(x);
    stopIfFault();
    if (i%200 == 100)
    {
      Serial1.print("Applying brake.");
      Serial1.print("M1 current: ");
      Serial1.println(md.getM1CurrentMilliamps());
      Serial1.print("M2 current: ");
      Serial1.println(md.getM2CurrentMilliamps());
    }
    delay(25);
  }
  md.setM1Speed(Speed0);
  md.setM2Speed(Speed0);
  Serial1.print("Brake applied!");
}

void setup()
{
  Serial1.begin(19200);
  Serial1.println("Dual VNH5019 Motor Shield");
  md.init(); //Motor shield Initilization 
}

void loop()
{
//Forward And back Test
  md.setM1Speed(Speed0);
  md.setM2Speed(Speed0);
  stopIfFault();
  
  forward();
  delay(10);
  back();
  delay(10);
  brake();
  stopIfFault();
  md.setM1Speed(Speed0);
  md.setM2Speed(Speed0);
  while(1); 
}

