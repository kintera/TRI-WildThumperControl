// Initial backend: original two-channel Mega/Pololu hardware. No synthetic sensors.
#include "DualVNH5019MotorShieldMega.h"
DualVNH5019MotorShield md;
#define LINK Serial1
#define BAUD 19200 // Match both XBee UARTs and PC; 115200 optional after testing.
uint8_t buf[55], pos=0, expected=0, txSeq=0, lastSeq=0;
uint32_t lastByte=0,lastDrive=0,lastStep=0,lastReport=0;
bool armed=false,fault=false; int16_t lt=0,rt=0,ln=0,rn=0;
uint16_t crc(const uint8_t *p,uint8_t n){uint16_t c=0xffff;while(n--){c^=(uint16_t)*p++<<8;for(int i=0;i<8;i++)c=c&0x8000?(c<<1)^0x1021:c<<1;}return c;}
void put16(uint8_t *p,uint16_t x){p[0]=x;p[1]=x>>8;}
uint16_t get16(const uint8_t *p){return (uint16_t)p[0]|((uint16_t)p[1]<<8);}
void stop(){armed=false;lt=rt=ln=rn=0;md.setSpeeds(0,0);}
void ack(uint8_t seq){uint8_t p[8]={0xa5,0x5a,1,4,txSeq++,seq,0,0};put16(p+6,crc(p+2,4));if(LINK.availableForWrite()>=8)LINK.write(p,8);}
void command(uint8_t *b){uint8_t n=b[2],t=b[3],s=b[4];
 if(t==2 && n==0){stop();return;}
 if(t==1 && n==0){stop();if(!fault&&!md.getM1Fault()&&!md.getM2Fault()){armed=true;lastSeq=s;lastDrive=millis();ack(s);}return;}
 if(t==3 && n==4 && armed){uint8_t delta=s-lastSeq;if(!delta||delta>=128)return;int16_t l=get16(b+5),r=get16(b+7);if(l< -400||l>400||r< -400||r>400){stop();return;}lastSeq=s;lastDrive=millis();lt=l;rt=r;if(!l&&!r){ln=rn=0;md.setSpeeds(0,0);}return;}
}
void receive(uint8_t c){if(millis()-lastByte>50){pos=expected=0;}lastByte=millis();if(!pos){if(c==0xa5)buf[pos++]=c;return;}if(pos==1&&c!=0x5a){pos=0;if(c==0xa5)buf[pos++]=c;return;}buf[pos++]=c;if(pos==3){if(c>48){pos=expected=0;return;}expected=c+7;}if(expected&&pos==expected){if(crc(buf+2,expected-4)==get16(buf+expected-2))command(buf);pos=expected=0;}}
int16_t approach(int16_t a,int16_t b){return a<b?min((int)a+12,(int)b):max((int)a-12,(int)b);}
void report(){uint8_t p[25]={0xa5,0x5a,18,16,0};p[4]=txSeq++;p[5]=(armed?1:0)|(fault?2:0);p[6]=2;put16(p+7,ln);put16(p+9,rn);for(uint8_t i=0;i<6;i++)put16(p+11+2*i,65535); // Bank current is NOT individual wheel current.
 // Capability 2: slot 0 = left bank, slot 3 = right bank; others unavailable.
 put16(p+11,md.getM2CurrentMilliamps());put16(p+17,md.getM1CurrentMilliamps());put16(p+23,crc(p+2,21));if(LINK.availableForWrite()>=25)LINK.write(p,25);}
void setup(){md.init();stop();LINK.begin(BAUD);}
void loop(){uint32_t now=millis();if(md.getM1Fault()||md.getM2Fault()){fault=true;stop();}if(armed&&now-lastDrive>=250)stop();for(uint8_t i=0;i<64&&LINK.available();i++)receive(LINK.read());if(now-lastStep>=10){lastStep=now;if(armed&&!fault){ln=approach(ln,lt);rn=approach(rn,rt);md.setSpeeds(-rn,ln);}}if(now-lastReport>=100){lastReport=now;report();}}
