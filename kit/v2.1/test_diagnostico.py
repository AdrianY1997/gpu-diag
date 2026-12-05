import unittest
import tempfile
from pathlib import Path
from xml.etree import ElementTree as ET
from diagnostico import guard, parse_nvidia, LIMITS, NVIDIA_LIMITS, archive_run, amd_sensors

class DiagnosticTests(unittest.TestCase):
    def test_nvidia_thermal(self):
        g=ET.fromstring('''<gpu><temperature><gpu_temp>62 C</gpu_temp><memory_temp>N/A</memory_temp></temperature><fan_speed>42 %</fan_speed><fb_memory_usage><used>123 MiB</used></fb_memory_usage><gpu_power_readings><instant_power_draw>115.50 W</instant_power_draw></gpu_power_readings></gpu>''')
        v=parse_nvidia(g)
        self.assertEqual(v['temp1_C'],62)
        self.assertIsNone(v['temp3_C'])
        self.assertEqual(v['vram_used_bytes'],123*1048576)
        self.assertEqual(v['power_W'],115.5)
        self.assertIsNone(guard(v,{1},NVIDIA_LIMITS))
        self.assertIsNotNone(guard(v,{1,3},NVIDIA_LIMITS))
        self.assertIsNotNone(guard({'temp1_C':80},{1},NVIDIA_LIMITS))
    def test_amd_guard(self):
        self.assertIsNone(guard({'temp1_C':64,'temp2_C':85,'temp3_C':80},{1,2,3},LIMITS))
        self.assertIsNotNone(guard({'temp1_C':64,'temp2_C':100},{1,2},LIMITS))
        self.assertIsNotNone(guard({'temp1_C':64,'temp2_C':None},{1,2},LIMITS))
        self.assertIsNotNone(guard({'temp1_C':64,'temp2_C':80,'temp3_C':95},{1,2},LIMITS))
    def test_amd_hwmon_labels(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp); h=p/'hwmon/hwmon0'; h.mkdir(parents=True)
            for k,v in {'name':'amdgpu','temp1_label':'edge','temp1_input':'55000','temp3_label':'junction','temp3_input':'76000','temp2_label':'mem','temp2_input':'81000'}.items(): (h/k).write_text(v)
            s=amd_sensors(p)
            self.assertEqual((s['temp1_C'],s['temp2_C'],s['temp3_C']),(55,76,81))
    def test_zip(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'RTX-01';p.mkdir(); (p/'summary.json').write_text('{}')
            import zipfile
            with zipfile.ZipFile(archive_run(p)) as z:
                self.assertEqual(z.read('RTX-01/summary.json'),b'{}')

if __name__=='__main__': unittest.main()
