# Global Earthquake ETL Pipeline

โปรเจกต์ระบบดึงข้อมูลเหตุการณ์แผ่นดินไหวทั่วโลกแบบเรียลไทม์จาก USGS Open API นำมาทำความสะอาดและจัดระเบียบโครงสร้างข้อมูลด้วย Python ก่อนบันทึกลงสู่ฐานข้อมูล SQL Server แบบป้องกันข้อมูลซ้ำ เพื่อเตรียมพร้อมสำหรับการวิเคราะห์และนำไปใช้งานต่อ

### เครื่องมือที่ใช้
- **Python (`requests`, `pandas`, `pyodbc`):** ดึงข้อมูล GeoJSON จาก REST API ทำความสะอาดข้อมูล และเชื่อมต่อฐานข้อมูล
- **Microsoft SQL Server:** จัดเก็บข้อมูลเชิงสัมพันธ์ในตารางปลายทาง (`global_earthquakes`) พร้อมบันทึกเวลาการนำเข้าข้อมูล (`loaded_at`)

### ขั้นตอนการทำงาน Pipeline (ETL Workflow)
1. **Extract (`earthquake_etl.py`):** เชื่อมต่อ USGS API (`all_day.geojson`) เพื่อดึงข้อมูลเหตุการณ์แผ่นดินไหวล่าสุดในรอบ 24 ชั่วโมง
2. **Transform (`earthquake_etl.py`):** แปลงข้อมูล Nested GeoJSON เป็นรูปแบบ DataFrame โดยปรับปรุงข้อมูลดังนี้:
   - แปลง Unix Timestamp เป็นวันที่ (`event_date`) และเวลา (`event_time`) ตามเขตเวลาประเทศไทย (UTC+7)
   - แบ่งแยกชื่อประเทศ รัฐ หรือภูมิภาค (`region`) ออกจากรายละเอียดสถานที่ (`place`)
   - จัดรูปแบบพิกัด (`latitude`, `longitude`) และความลึก (`depth`)
   - จัดระดับความรุนแรงตามมาตราริกเตอร์ (`severity`) ตั้งแต่ `Micro` ถึง `Great` และคัดกรองข้อมูลที่ไม่มีค่าความรุนแรงออก
3. **Load (`earthquake_etl.py` & `earthquakeDB.sql`):** นำเข้าข้อมูลที่ทำความสะอาดแล้วลงตาราง `global_earthquakes` ผ่านรูปแบบ **Delete-Insert** เพื่อป้องกันข้อมูลซ้ำซ้อนและอัปเดตข้อมูลให้เป็นปัจจุบันเสมอ


**แหล่งข้อมูล:** สำนักงานสำรวจธรณีวิทยาสหรัฐอเมริกา (United States Geological Survey) - USGS Earthquake Hazards Program
