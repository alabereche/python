# 🌍 ميزات اللغة العربية - Python App Sandbox

## 📱 دعم البيئة العربية

تم تصميم هذا النظام لدعم اختبار التطبيقات في البيئة العربية مع مراعاة الخصائص المحلية.

### 🇩🇿 بروفايل الجزائر (مثال)
```json
{
  "profile_id": "algeria-desktop-001",
  "display_name": "سطح المكتب - الجزائر",
  "device_type": "desktop",
  "os": "Ubuntu",
  "os_version": "22.04",
  "cpu": "4 vCPU", 
  "ram": "8GB",
  "screen": "1920x1080",
  "locale": "ar_DZ",
  "timezone": "Africa/Algiers",
  "network": {
    "type": "ethernet",
    "bandwidth_limit": "50Mbps",
    "latency_ms": 30
  },
  "custom_env": {
    "LANG": "ar_DZ.UTF-8",
    "LC_ALL": "ar_DZ.UTF-8",
    "COUNTRY": "Algeria",
    "CURRENCY": "DZD"
  }
}
```

### 🇸🇦 بروفايل السعودية (مثال)
```json
{
  "profile_id": "saudi-mobile-001", 
  "display_name": "جهاز محمول - السعودية",
  "device_type": "android",
  "os": "Android",
  "os_version": "13",
  "cpu": "8 ARM64",
  "ram": "8GB",
  "screen": "1080x2400",
  "locale": "ar_SA",
  "timezone": "Asia/Riyadh",
  "network": {
    "type": "mobile_5g",
    "bandwidth_limit": "100Mbps",
    "latency_ms": 25
  },
  "sensors": [
    {
      "type": "gps",
      "enabled": true,
      "data": {"lat": 24.7136, "lng": 46.6753}
    }
  ],
  "custom_env": {
    "LANG": "ar_SA.UTF-8",
    "COUNTRY": "Saudi Arabia",
    "CURRENCY": "SAR"
  }
}
```

## 💻 مثال تطبيق عربي

```python
#!/usr/bin/env python3
"""
تطبيق تجريبي باللغة العربية لاختبار الساندبوكس
Arabic Demo Application for Sandbox Testing
"""

from sandbox_sdk import SandboxProfile, get_profile, log_to_sandbox
import json
from datetime import datetime


def main():
    """الدالة الرئيسية للتطبيق"""
    
    print("🌟 تطبيق تجريبي عربي للساندبوكس")
    print("=" * 40)
    
    log_to_sandbox("بدء التطبيق العربي", "INFO")
    
    # الحصول على معلومات الجهاز
    sandbox = SandboxProfile()
    profile = get_profile()
    
    # عرض معلومات الجهاز
    print(f"📱 اسم الجهاز: {profile.get('display_name', 'غير معروف')}")
    print(f"🆔 معرف الجهاز: {profile.get('device_uuid', 'غير معروف')}")
    print(f"💻 نظام التشغيل: {profile.get('os', 'غير معروف')} {profile.get('os_version', '')}")
    
    # معلومات المنطقة والوقت
    locale_info = sandbox.get_locale_info()
    print(f"🌍 المنطقة: {locale_info.get('locale', 'غير معروف')}")
    print(f"🕐 المنطقة الزمنية: {locale_info.get('timezone', 'غير معروف')}")
    
    # اختبار حسب نوع الجهاز
    device_type = sandbox.get_device_type()
    
    if device_type == "android":
        test_mobile_features(sandbox)
    elif device_type == "desktop":
        test_desktop_features(sandbox)
    elif device_type == "server":
        test_server_features(sandbox)
    
    print("\n✅ تم إكمال الاختبار بنجاح!")
    log_to_sandbox("تم إكمال التطبيق العربي بنجاح", "INFO")


def test_mobile_features(sandbox):
    """اختبار ميزات الجهاز المحمول"""
    print("\n📱 اختبار ميزات الجهاز المحمول:")
    
    sensors = sandbox.get_sensors()
    
    for sensor in sensors:
        if sensor['enabled']:
            if sensor['type'] == 'gps':
                lat, lng = sensor['data']['lat'], sensor['data']['lng']
                print(f"  📍 الموقع الحالي: {lat}, {lng}")
                log_to_sandbox(f"موقع GPS: {lat}, {lng}", "DEBUG")
                
            elif sensor['type'] == 'accelerometer':
                accel = sensor['data']
                print(f"  📱 مقياس التسارع: X={accel['x']} Y={accel['y']} Z={accel['z']}")
                
    # اختبار الشبكة
    network = sandbox.get_network_info()
    if network['type'] in ['mobile_4g', 'mobile_5g']:
        print(f"  📶 شبكة محمولة: {network['type']}")
        print("  💾 تفعيل وضع توفير البيانات")


def test_desktop_features(sandbox):
    """اختبار ميزات سطح المكتب"""
    print("\n🖥️ اختبار ميزات سطح المكتب:")
    
    hw_info = sandbox.get_hardware_info()
    print(f"  ⚡ المعالج: {hw_info.get('cpu', 'غير معروف')}")
    print(f"  💾 الذاكرة: {hw_info.get('ram', 'غير معروف')}")
    
    if hw_info.get('screen'):
        print(f"  🖼️ دقة الشاشة: {hw_info['screen']}")


def test_server_features(sandbox):
    """اختبار ميزات الخادم"""
    print("\n🖧 اختبار ميزات الخادم:")
    
    print("  ⚡ تشغيل مهام الخادم...")
    print("  📊 معالجة البيانات...")
    print("  🔄 مزامنة قاعدة البيانات...")


if __name__ == "__main__":
    main()
```

## 🌐 اختبار التطبيقات متعددة اللغات

### إنشاء بروفايلات للدول العربية
```python
# إنشاء بروفايل للإمارات
uae_profile = {
    "display_name": "جهاز محمول - الإمارات",
    "locale": "ar_AE", 
    "timezone": "Asia/Dubai",
    "custom_env": {
        "COUNTRY": "UAE",
        "CURRENCY": "AED",
        "LANG": "ar_AE.UTF-8"
    }
}

# إنشاء بروفايل لمصر  
egypt_profile = {
    "display_name": "سطح المكتب - مصر",
    "locale": "ar_EG",
    "timezone": "Africa/Cairo", 
    "custom_env": {
        "COUNTRY": "Egypt",
        "CURRENCY": "EGP",
        "LANG": "ar_EG.UTF-8"
    }
}
```

### اختبار التطبيقات حسب المنطقة
```python
from sandbox_sdk import get_profile

def adapt_for_region():
    profile = get_profile()
    locale = profile.get('locale', 'en_US')
    
    if locale.startswith('ar_'):
        # تطبيق الإعدادات العربية
        print("تم تفعيل الواجهة العربية")
        
        if locale == 'ar_SA':
            currency = "ريال سعودي"
        elif locale == 'ar_EG':
            currency = "جنيه مصري"
        elif locale == 'ar_DZ':
            currency = "دينار جزائري"
        else:
            currency = "عملة عربية"
            
        print(f"العملة المحلية: {currency}")
```

## 🕐 اختبار المناطق الزمنية

```python
from datetime import datetime
from sandbox_sdk import SandboxProfile

def test_timezone_handling():
    sandbox = SandboxProfile()
    locale_info = sandbox.get_locale_info()
    
    timezone = locale_info.get('timezone', 'UTC')
    
    # أوقات الصلاة للمناطق العربية
    prayer_times = {
        "Asia/Riyadh": "أوقات الصلاة - الرياض",
        "Africa/Cairo": "أوقات الصلاة - القاهرة", 
        "Africa/Algiers": "أوقات الصلاة - الجزائر",
        "Asia/Dubai": "أوقات الصلاة - دبي"
    }
    
    if timezone in prayer_times:
        print(f"🕌 {prayer_times[timezone]}")
        print(f"⏰ المنطقة الزمنية: {timezone}")
```

## 📋 قائمة التحقق للاختبار العربي

### ✅ اختبارات اللغة والمنطقة
- [ ] النص العربي يظهر بشكل صحيح
- [ ] اتجاه النص من اليمين إلى اليسار (RTL)
- [ ] التواريخ تظهر بالتقويم الهجري (إذا مطلوب)
- [ ] العملات المحلية تظهر بشكل صحيح
- [ ] أوقات الصلاة (للتطبيقات الدينية)

### ✅ اختبارات الشبكة
- [ ] سرعة الإنترنت في المنطقة
- [ ] زمن الاستجابة (Latency) للخوادم المحلية
- [ ] اختبار الاتصال بالخدمات المحلية

### ✅ اختبارات الأجهزة المحمولة
- [ ] معايرة نظام تحديد المواقع (GPS)
- [ ] اختبار أجهزة الاستشعار
- [ ] اختبار الشبكات المحمولة (4G/5G)

---

**ملاحظة مهمة**: هذا النظام مخصص للاختبار والتطوير فقط ولا يقوم بتغيير أي معرفات حقيقية للجهاز أو النظام.