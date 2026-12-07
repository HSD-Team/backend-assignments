from dataclasses import dataclass

class CapacityFullError(Exception):
    pass

class AlreadyRegisteredError(Exception):
    pass

@dataclass
class Member:
    ad: str
    bolum: str

@dataclass
class Event:
    baslik: str
    tarih: str
    kontenjan: int
    kayitli_uyeler: list[Member]

    def register(self, member):
        if member in self.kayitli_uyeler:
            raise AlreadyRegisteredError(f"{member.ad} bu etkinlige zaten kayitli.")
        if len(self.kayitli_uyeler) >= self.kontenjan:
            raise CapacityFullError(f"{self.baslik} etkinligi icin kontenjan dolu.")
        self.kayitli_uyeler.append(member)

@dataclass
class Announcement:
    baslik: str
    metin: str
    tarih: str

uye1 = Member("Erva", "Yapay Zeka ve Veri Muhendisligi")
uye2 = Member("Zeynep", "Bilgisayar Muhendisligi")
uye3 = Member("Ahmet", "Yazilim Muhendisligi")

etkinlik = Event("Python Backend Atolyesi", "15.12.2026", 2, [])
duyuru = Announcement("Atolye Duyurusu", "Kontenjan 2 kisi ile sinirlidir.", "07.12.2026")

print(f"Duyuru: {duyuru.baslik} - {duyuru.metin} ({duyuru.tarih})")

try:
    etkinlik.register(uye1)
    print(f"{uye1.ad} kayit oldu.")
except (AlreadyRegisteredError, CapacityFullError) as e:
    print("Hata:", e)

try:
    etkinlik.register(uye1)
    print(f"{uye1.ad} kayit oldu.")
except (AlreadyRegisteredError, CapacityFullError) as e:
    print("Hata:", e)

try:
    etkinlik.register(uye2)
    print(f"{uye2.ad} kayit oldu.")
except (AlreadyRegisteredError, CapacityFullError) as e:
    print("Hata:", e)

try:
    etkinlik.register(uye3)
    print(f"{uye3.ad} kayit oldu.")
except (AlreadyRegisteredError, CapacityFullError) as e:
    print("Hata:", e)

print("Kayitli uyeler:", etkinlik.kayitli_uyeler)