# Ghar Presence — apna system (bina node, bina chip)

## Ye kya karta hai
Laptop se ghar ke WiFi pe connected devices check karta hai aur batata hai
**kaun ghar pe hai**. Koi chip, koi node, koi camera nahi chahiye.

## Ye kya NAHI karta
- Ye **nahi** batata ke koi kis kamre me hai — wo bina node ke mumkin nahi.
- Ye nahi batata ke koi hil raha hai, saans kaisi hai, ya gir gaya hai.
- Sirf ye batata hai: is shakhs ka phone WiFi pe hai = wo ghar pe hai.

## Chalane ka tareeqa (laptop pe)
1. Python 3 install karo (python.org se) — agar pehle se hai to skip.
2. Ye folder laptop me copy karo.
3. `start.bat` pe double-click karo (ya terminal me `python presence.py`).
4. Browser me kholo: **http://localhost:8000**

## Pehli baar setup
1. Dashboard pe **Anjan Devices** me jo MAC address dikhen, wo tumhare ghar
   ke phone hain.
2. `devices.json` kholo, har MAC ke saamne naam likh do, misal:
   `"mac": "aa:bb:cc:dd:ee:ff", "name": "Hassan ka phone"`
3. Save karo — agle scan (1 minute) me naam dashboard pe aajaye ga.

## Zaroori baatein
- Laptop **on** aur **ghar ke WiFi pe** ho to hi chalega. Laptop band = system band.
- Har 60 second me khud check karta hai. "Abhi Check Karo" button se foran check.
- Phone ka MAC: ghar ke WiFi ke liye har phone ka ek fixed "private address"
  hota hai — wo nahi badalta. Agar koi phone baar baar anjan dikhe to uska
  MAC dobara likh do.
- Sirf wo log dikhen ge jin ka phone WiFi pe connected ho. Phone ka WiFi
  band ho to wo "Bahar" dikhe ga.
