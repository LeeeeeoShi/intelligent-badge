"""Read-only check of D01 receipts. Usage: python3 check.py D01 empty_folder"""
from pathlib import Path
import json,csv,sys
if not __debug__:raise ValueError('Assertions required')
D,O=map(Path,sys.argv[1:]);O.mkdir(parents=True,exist_ok=True)
def save(name,rows):
 with (O/name).open('x',encoding='utf-8-sig',newline='') as h:csv.writer(h).writerows(rows)
def read(k):return json.loads((D/'checks'/(k+'.json')).read_bytes())
def schema(key):
 s=read('sch'+key);b=read('pcb'+key)
 assert s['pass'] and b['pass'] and not s['drc'] and not b['rats']
 cc={c['props']['Designator']:c for c in s['net']['components'].values()}
 pins={(d,p):x['net']for d,c in cc.items()for p,x in c['pinInfoMap'].items()}
 assert len(cc)==230 and len(pins)==740
 for d,p,n,*_ in b['pads']:
  if p:assert pins[d,p]==n
 return cc,pins
cc,nn=schema('Ext16B');base,local=schema('S2');assert nn==local
nets="""U1 GND VDD_3V17 EN SD_MISO IMU_INT KEY_MAIN KEY_MODE SD_MOSI PDM_CLK SD_CS SDA SD_SCK SCL I2S_BCLK GND PDM_DATA _ _ _ _ _ _ I2S_LRCK I2S_DOUT BOOT EXP_INT _ _ LCD_CS LCD_SCK LCD_IO1 _ LCD_IO3 UART_RX UART_TX LCD_IO2 LCD_IO0 GND GND
U25 BRIDGE_3V3 GND TX_PC RX_PC RTS_PC DTR_PC BRIDGE_3V3 BRIDGE_3V3 ACT_N GND BRIDGE_DTR BRIDGE_RTS UART_TX UART_RX VDD_3V17 BRIDGE_3V3 _
U26 LCD_IO0 LCD_IO1 LCD_IO2 LCD_IO3 VDD_3V17 VDD_3V17 GND GND LCD_SDA3 LCD_SDA2 LCD_SDA1 LCD_SDA0 LCD_IO_2V5 VDD_3V17 VDD_3V17 VDD_3V17
U27 LCD_CS LCD_SCK LCD_RST GND VDD_3V17 VDD_3V17 GND GND _ LCD_RST_2V5 LCD_SCL_2V5 LCD_CS_2V5 LCD_IO_2V5 VDD_3V17 VDD_3V17 VDD_3V17
U6 GND GND GND IMU_INT VDD_3V17 GND GND VDD_3V17 _ VDD_3V17 _ VDD_3V17 SCL SDA
U29 PDM_DATA GND GND PDM_CLK VDD_3V17
U30 GND GND GND BTN_MAIN CHG_N INPUT_OK_N MOTOR_EN GND _ _ BACKLIGHT LCD_RST EXP_INT SCL SDA VDD_3V17
U31 GND BAT BAT GND _ GND SCL SDA GND
SD1 SD_DAT2 SD_CS SD_MOSI VDD_3V17 SD_SCK GND SD_MISO SD_DAT1 GND
J5 BL_K VSYS LCD_SDA0 LCD_SDA1 LCD_SDA2 LCD_SDA3 LCD_CS_2V5 LCD_SCL_2V5 _ LCD_RST_2V5 LCD_IO_2V5 VDD_3V17 GND _ _ _ _ _ GND
J6 SPK_P SPK_N _ _
J7 VDD_3V17 MOTOR_N _ _
U28 I2S_DOUT GND GND AMP_SD _ _ VDD_3V17 VDD_3V17 SPK_P SPK_N GND _ _ I2S_LRCK GND I2S_BCLK GND
Q1 BL_GATE BL_SENSE BL_K
Q8 MOTOR_G GND MOTOR_N
U8 BL_OP GND BL_REF BL_SENSE VDD_3V17
U7 LCD_IO_2V5 GND VDD_3V17 VDD_3V17 GND
Q101 BOOT_EN_BASE BRIDGE_RTS EN
Q102 BOOT_IO_BASE BRIDGE_DTR BOOT"""
rows=[['位号','型号','脚','原生脚名','D03预期网络','S2与外盘图板','相关同网脚（除供电和地）']]
for line in nets.splitlines():
 d,*vals=line.split();assert len(cc[d]['pinInfoMap'])==len(vals)
 for i,x in enumerate(vals,1):
  p='SH' if (d,i)==('SD1',9)else'MP'if(d,i)==('J5',19)else str(i)
  n='' if x=='_'else x;assert nn[d,p]==n,(d,p,x)
  related=''if n in ('','GND','VDD_3V17','BAT','VSYS','BRIDGE_3V3','LCD_IO_2V5')else' '.join(sorted(a+'.'+b for (a,b),v in nn.items()if v==n and (a,b)!=(d,p)))
  rows.append([d,cc[d]['props'].get('Manufacturer Part'),p,cc[d]['pinInfoMap'][p]['name'],x,'相符',related])
print('parts',len(nets.splitlines()),'pins',len(rows)-1)
save('数字接口逐脚.csv',rows)
def res(i,v,n,p):
 d='R'+str(i);assert cc[d]['props']['Value']==v+'Ω'and {nn[d,'1'],nn[d,'2']}=={n,p}
for i,n in enumerate(['LCD_IO0','LCD_IO1','LCD_IO2','LCD_IO3','LCD_SCK'],126):res(i,'47k',n,'GND')
for i,n in enumerate(['SD_DAT1','SD_MISO','SD_MOSI','SD_CS','SD_DAT2'],201):res(i,'10k',n,'VDD_3V17')
for i,n in zip([1,2,31,32,27,28,98],['EN','BOOT','LCD_CS','LCD_RST','KEY_MAIN','KEY_MODE','EXP_INT']):res(i,'10k',n,'VDD_3V17')
for i,n in [(25,'SDA'),(26,'SCL')]:res(i,'4.7k',n,'VDD_3V17')
res(99,'47k','AMP_SD','VDD_3V17');res(35,'3k','BACKLIGHT','GND');res(34,'3.9k','BL_REF','GND');res(33,'100k','BACKLIGHT','BL_REF');res(38,'1.8','BL_SENSE','GND');res(109,'3k','MOTOR_G','GND');res(100,'100','MOTOR_G','MOTOR_EN')
w=[['主轨V','弱上拉假设kΩ','P3输入时门极V','P6输入时BL_REF mV','零失调理想灯电流mA','P6预置高时理想灯电流mA','P3预置高时门极V','边界']]
for volt in [3,3.17,3.366]:
 for rp in [50,100,150]:
  r=1/(1/3+1/103.9);vref=volt*r/(r+rp)*3.9/103.9
  w.append([volt,rp,volt*3/(rp+3.1),1000*vref,1000*vref/1.8,1000*volt*3.9/(103.9*1.8),volt*3/3.1,'100k为典型，其余为压力假设。理想运放与电源，未计失调、摆幅、LED压降及输出阻抗'])
save('上电偏置.csv',w)
