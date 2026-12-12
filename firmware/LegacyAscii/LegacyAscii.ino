#include "DualVNH5019MotorShieldMega.h"
#include <stdlib.h>
#include <string.h>
DualVNH5019MotorShield md;
#define LINK Serial1 // Change to Serial for USB bench testing; reboot after uploading.
const unsigned long TIMEOUT=250, STEP_MS=10;
const int MAX_SPEED=400, STEP=12;
int leftTarget=0,rightTarget=0,leftNow=0,rightNow=0;
bool fault=false, armed=false;
unsigned long lastDrive=0,lastStep=0,lastReport=0;
char buf[48]; byte pos=0; bool discard=false;
void stopMotors(){ armed=false; leftTarget=rightTarget=leftNow=rightNow=0; md.setSpeeds(0,0); }
int approach(int a,int b){ return a<b ? min(a+STEP,b) : max(a-STEP,b); }
bool number(char *s,long &v){ if(!s || !*s)return false; char *end; v=strtol(s,&end,10); return *end==0 && v>=-400 && v<=400; }
void command(char *s){
 if(!strcmp(s,"STOP")){stopMotors();return;}
 if(!strcmp(s,"ARM")){stopMotors();if(!fault && !md.getM1Fault() && !md.getM2Fault()){armed=true;lastDrive=millis();}return;}
 if(!strncmp(s,"D,",2)){
  char *a=s+2,*b=strchr(a,','); long l,r;
  if(b){*b++=0;if(number(a,l)&&number(b,r)&&armed&&!fault){leftTarget=l;rightTarget=r;lastDrive=millis();if(l==0&&r==0){leftNow=rightNow=0;md.setSpeeds(0,0);}return;}}
 }
 stopMotors();
}
void setup(){LINK.begin(19200);md.init();stopMotors();}
void loop(){
 unsigned long now=millis();
 if(md.getM1Fault()||md.getM2Fault()){fault=true;stopMotors();}
 if(armed && now-lastDrive>=TIMEOUT)stopMotors();
 for(byte n=0;n<48 && LINK.available();n++){
  char c=LINK.read();if(c=='\n'){if(!discard){buf[pos]=0;command(buf);}pos=0;discard=false;}
  else if(c=='\r'){}else if(!discard){if(pos<sizeof(buf)-1)buf[pos++]=c;else{discard=true;stopMotors();}}
 }
 if(now-lastStep>=STEP_MS){lastStep=now;if(armed&&!fault){leftNow=approach(leftNow,leftTarget);rightNow=approach(rightNow,rightTarget);md.setSpeeds(-rightNow,leftNow);}}
 if(now-lastReport>=200 && LINK.availableForWrite()>=48){lastReport=now;LINK.print(F("T,"));LINK.print(armed);LINK.print(',');LINK.print(fault);LINK.print(',');LINK.print(leftNow);LINK.print(',');LINK.print(rightNow);LINK.print(',');LINK.print(md.getM1CurrentMilliamps());LINK.print(',');LINK.println(md.getM2CurrentMilliamps());}
}
