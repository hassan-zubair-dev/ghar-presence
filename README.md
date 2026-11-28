![Ghar Presence](banner.png)

<div align="center">

# 🏠 Ghar Presence

**WiFi se kaun ghar pe hai — bina chip, bina node, bina camera ke**

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Windows-Laptop-0078D6?style=for-the-badge&logo=windows&logoColor=white)
![No Chip](https://img.shields.io/badge/No_Chip-Needed-22c55e?style=for-the-badge)
![No Camera](https://img.shields.io/badge/No_Camera-Privacy-22c55e?style=for-the-badge)

</div>

---

## ✨ Ye kya karta hai

|  |  |
|---|---|
| 🏠 | Laptop se ghar ke WiFi pe connected phone check karta hai |
| ✅ | Batata hai **kaun ghar pe hai** — naam ke saath |
| 🚶 | **Motion detection** — laptop wale kamre me koi hil raha hai to dashboard pe dikhata hai |
| 🔄 | Har 60 second me khud check karta hai |
| 🌐 | Dashboard browser me: `http://localhost:8000` |

## ❌ Ye kya NAHI karta

- **Kis kamre me** koi hai — ye nahi batata (wo bina node ke mumkin nahi)
- Saans, heartbeat ya girna — ye nahi pakarta
- Sirf ye batata hai: phone WiFi pe hai = shakhs ghar pe hai

## 🚀 Chalane ka tareeqa

```bash
# 1. Python 3 install karo (python.org se)
# 2. Ye folder laptop me copy karo
# 3. start.bat pe double-click karo (ya terminal me:)
python presence.py
# 4. Browser me kholo:
http://localhost:8000
```

## ⚙️ Pehli baar setup

1. Dashboard pe **Anjan Devices** me jo MAC address dikhen, wo tumhare ghar ke phone hain
2. `devices.json` kholo, har MAC ke saamne naam likh do:

```json
{"mac": "aa:bb:cc:dd:ee:ff", "name": "Hassan ka phone"}
```

3. Save karo — agle scan (1 minute) me naam dashboard pe aajaye ga

## 📋 Zaroori baatein

- 💻 Laptop **on** aur **ghar ke WiFi pe** ho to hi chalega — laptop band = system band
- 📱 Sirf wo log dikhen ge jin ka phone WiFi pe connected ho
- 🔒 Phone ka MAC ghar ke WiFi ke liye fixed rehta hai — baar baar nahi badalta
- 🆓 Koi kharcha nahi — na chip, na node, na koi subscription

---

<div align="center">

**Apna system, apne ghar ke liye 🏠**

</div>
