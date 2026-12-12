#include "DualVNH5019MotorShieldMega.h"

DualVNH5019MotorShield md;

void stopIfFault()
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
  for (int i = 400, x = -400; i >= -400, x <= 400; i--, x++)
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

void back() //move backwards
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

void brake() //Brake subroutine
{
  for (int i = -400, x = 400; i <= 0, x >= 0; i++, x--)
  {
    md.setM1Speed(i);
    md.setM2Speed(x);
    stopIfFault();
    if (i%200 == 100)
    {
      Serial1.print("M1 current: ");
      Serial1.println(md.getM1CurrentMilliamps());
      Serial1.print("M2 current: ");
      Serial1.println(md.getM2CurrentMilliamps());
    }
    delay(25);
  }
  md.setM1Speed(0);
  md.setM2Speed(0);
  Serial1.print("Brake applied!");
}

void setup()
{
  Serial1.begin(19200);
  Serial1.println("Dual VNH5019 Motor Shield");
  md.init();
}

void loop()
{
//Forward And back Test
  forward();
  delay(10);
  back();
  delay(10);
  brake();
  delay(10); 
  //set motors to full stop
  md.setM1Speed(0);
  md.setM2Speed(0);
  stopIfFault();
  //Test motor set 1
  for (int i = 0; i <= 400; i++)
  {
    md.setM1Speed(i);
    stopIfFault();
    if (i%200 == 100)
    {
      Serial1.print("Rirght Side spin up.");
      Serial1.print("M1 current: ");
      Serial1.println(md.getM1CurrentMilliamps());
    }
    delay(10);
  }
  
  for (int i = 400; i >= -400; i--)
  {
    md.setM1Speed(i);
    stopIfFault();
    if (i%200 == 100)
    {
      Serial1.print("Right side spin down.");
      Serial1.print("M1 current: ");
      Serial1.println(md.getM1CurrentMilliamps());
    }
    delay(10);
  }
  
  for (int i = -400; i <= 0; i++)
  {
    md.setM1Speed(i);
    stopIfFault();
    if (i%200 == 100)
    {
      Serial1.print("Right side brake.");
      Serial1.print("M1 current: ");
      Serial1.println(md.getM1CurrentMilliamps());
    }
    delay(10);
  }
  
  //Test motor set 2
  for (int i = 0; i <= 400; i++)
  {
    md.setM2Speed(i);
    stopIfFault();
    if (i%200 == 100)
    {
      Serial1.print("Left side spin up.");
      Serial1.print("M2 current: ");
      Serial1.println(md.getM2CurrentMilliamps());
    }
    delay(10);
  }
  
  for (int i = 400; i >= -400; i--)
  {
    md.setM2Speed(i);
    stopIfFault();
    if (i%200 == 100)
    {
      Serial1.print("Left side spin down.");
      Serial1.print("M2 current: ");
      Serial1.println(md.getM2CurrentMilliamps());
    }
    delay(10);
  }
  
  for (int i = -400; i <= 0; i++)
  {
    md.setM2Speed(i);
    stopIfFault();
    if (i%200 == 100)
    {
      Serial1.print("Left side brake.");
      Serial1.print("M2 current: ");
      Serial1.println(md.getM2CurrentMilliamps());
    }
    delay(10);
  }
  //Spin in place  
  for (int i = 0; i <= 400; i++)
  {
    md.setM1Speed(i);
    md.setM2Speed(i);
    stopIfFault();
    if (i%200 == 100)
    {
      Serial1.print("Spin 1.");
      Serial1.print("M1 current: ");
      Serial1.println(md.getM1CurrentMilliamps());
      Serial1.print("M2 current: ");
      Serial1.println(md.getM2CurrentMilliamps());
    }
    delay(10);
  }
  
  for (int i = 400; i >= -400; i--)
  {
    md.setM1Speed(i);
    md.setM2Speed(i);
    stopIfFault();
    if (i%200 == 100)
    {
      Serial1.print("Spin 2.");
      Serial1.print("M1 current: ");
      Serial1.println(md.getM1CurrentMilliamps());
      Serial1.print("M2 current: ");
      Serial1.println(md.getM2CurrentMilliamps());
    }
    delay(10);
  }
    for (int i = -400; i <= 0; i++)
  {
    md.setM1Speed(i);
    md.setM2Speed(i);
    stopIfFault();
    if (i%200 == 100)
    {
      Serial1.print("Spin Brake.");
      Serial1.print("M1 current: ");
      Serial1.println(md.getM1CurrentMilliamps());
      Serial1.print("M2 current: ");
      Serial1.println(md.getM2CurrentMilliamps());
    }
    delay(10);
  }
  while(1);
}
