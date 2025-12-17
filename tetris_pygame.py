import pygame
import random
import sys
import json
import os
from datetime import datetime

# Pygame başlatma
pygame.init()

# Renkler - Modern ve canlı palet
SIYAH = (15, 15, 25)
BEYAZ = (240, 240, 250)
GRI = (130, 130, 145)
KOYU_GRI = (25, 25, 40)
PANEL_RENK = (20, 20, 35, 180)  # Yarı saydam
YESIL = (0, 230, 120)
KIRMIZI = (255, 70, 90)
GRID_RENK = (35, 35, 50)
MAVI = (0, 150, 255)
MOR = (170, 0, 255)

# Yeni blok renkleri - Daha canlı ve modern
RENK_MAP = {
    'I': (0, 240, 255),      # Elektrik Mavi
    'O': (255, 220, 0),      # Altın Sarısı
    'T': (170, 0, 255),      # Mor
    'S': (0, 255, 140),      # Neon Yeşil
    'Z': (255, 50, 80),      # Kırmızı
    'J': (0, 150, 255),      # Kobalt Mavi
    'L': (255, 140, 0)       # Turuncu
}

# Gölge renkleri (daha koyu tonlar)
GOLGE_MAP = {k: tuple(int(c * 0.3) for c in v) for k, v in RENK_MAP.items()}

# Oyun ayarları
BLOK_BOYUT = 32
TAHTA_GENISLIK = 10
TAHTA_YUKSEKLIK = 20
KENAR_KALINLIK = 2

# Pencere boyutları
PANEL_GENISLIK = 250
EKRAN_GENISLIK = TAHTA_GENISLIK * BLOK_BOYUT + PANEL_GENISLIK
EKRAN_YUKSEKLIK = TAHTA_YUKSEKLIK * BLOK_BOYUT

# YERLEŞTİRME GECİKMESİ (Lock Delay)
YERLESTIRME_SURESI = 500  # ms - Blok yere değdikten sonra bekleme süresi

# Tetris parçaları
PARCALAR = {
    'I': [[1, 1, 1, 1]],
    'O': [[1, 1],
          [1, 1]],
    'T': [[0, 1, 0],
          [1, 1, 1]],
    'S': [[0, 1, 1],
          [1, 1, 0]],
    'Z': [[1, 1, 0],
          [0, 1, 1]],
    'J': [[1, 0, 0],
          [1, 1, 1]],
    'L': [[0, 0, 1],
          [1, 1, 1]]
}

SKORLAR_DOSYA = "tetris_skorlar.json"

# Arka plan görselini yükle
try:
    ARKAPLAN_GORUSEL = pygame.image.load("C:/Users/trknt/Desktop/deneme/tetris_bg.png")
    ARKAPLAN_GORUSEL = pygame.transform.scale(ARKAPLAN_GORUSEL, (EKRAN_GENISLIK, EKRAN_YUKSEKLIK))
    ARKAPLAN_VAR = True
except:
    ARKAPLAN_VAR = False
    print("Arka plan görseli (tetris_bg.png) bulunamadı. Varsayılan renkli arka plan kullanılacak.")

# Font yükleme
def font_yukle(boyut):
    try:
        # Önce font.ttf dosyasını dene
        return pygame.font.Font("font.ttf", boyut)
    except:
        try:
            # Sonra sistem fontlarından pixelated bir font bulmaya çalış
            return pygame.font.SysFont('couriernew', boyut, bold=True)
        except:
            return pygame.font.Font(None, boyut)

def skorlari_yukle():
    if os.path.exists(SKORLAR_DOSYA):
        try:
            with open(SKORLAR_DOSYA, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []
    return []

def skor_kaydet(isim, skor, seviye):
    """Aynı kullanıcı adı için sadece en yüksek skoru tut"""
    skorlar = skorlari_yukle()
    
    # Aynı isimli kayıt var mı kontrol et
    mevcut_kayit = None
    for kayit in skorlar:
        if kayit['isim'].lower() == isim.lower():
            mevcut_kayit = kayit
            break
    
    # Eğer mevcut kayıt varsa ve yeni skor daha yüksekse güncelle
    if mevcut_kayit:
        if skor > mevcut_kayit['skor']:
            mevcut_kayit['skor'] = skor
            mevcut_kayit['seviye'] = seviye
            mevcut_kayit['tarih'] = datetime.now().strftime("%Y-%m-%d %H:%M")
    else:
        # Yeni kayıt ekle
        skorlar.append({
            'isim': isim,
            'skor': skor,
            'seviye': seviye,
            'tarih': datetime.now().strftime("%Y-%m-%d %H:%M")
        })
    
    # Skora göre sırala ve en iyi 50'yi tut
    skorlar = sorted(skorlar, key=lambda x: x['skor'], reverse=True)[:50]
    
    with open(SKORLAR_DOSYA, 'w', encoding='utf-8') as f:
        json.dump(skorlar, f, ensure_ascii=False, indent=2)

def yeni_parca():
    parca_tipi = random.choice(list(PARCALAR.keys()))
    return {
        'tip': parca_tipi,
        'sekil': [satir[:] for satir in PARCALAR[parca_tipi]],
        'x': 3,
        'y': 0,
        'yerde_sure': 0,  # Yerde bekleme süresi
        'yerde': False     # Yere değdi mi?
    }

def parca_dondur(parca):
    yeni_sekil = list(zip(*parca['sekil'][::-1]))
    return [[col for col in satir] for satir in yeni_sekil]

def carpismaya_bak(tahta, parca, ofset_x=0, ofset_y=0):
    for y, satir in enumerate(parca['sekil']):
        for x, hucre in enumerate(satir):
            if hucre:
                yeni_x = parca['x'] + x + ofset_x
                yeni_y = parca['y'] + y + ofset_y
                if (yeni_x < 0 or yeni_x >= TAHTA_GENISLIK or 
                    yeni_y >= TAHTA_YUKSEKLIK or 
                    (yeni_y >= 0 and tahta[yeni_y][yeni_x])):
                    return True
    return False

def parcayi_yerlestir(tahta, parca):
    for y, satir in enumerate(parca['sekil']):
        for x, hucre in enumerate(satir):
            if hucre and parca['y'] + y >= 0:
                tahta[parca['y'] + y][parca['x'] + x] = parca['tip']

def satirlari_temizle(tahta):
    temizlenen = 0
    y = TAHTA_YUKSEKLIK - 1
    while y >= 0:
        if all(tahta[y]):
            del tahta[y]
            tahta.insert(0, [None] * TAHTA_GENISLIK)
            temizlenen += 1
        else:
            y -= 1
    return temizlenen

def golge_pozisyonunu_bul(tahta, parca):
    """Parçanın düşeceği yeri bul (gölge için)"""
    golge_y = parca['y']
    while not carpismaya_bak(tahta, {'sekil': parca['sekil'], 'x': parca['x'], 'y': golge_y}, ofset_y=1):
        golge_y += 1
    return golge_y

def blok_ciz(ekran, x, y, renk, golge=False):
    """Geliştirilmiş 3D blok çizimi"""
    if golge:
        # Gölge blok - sadece çerçeve
        pygame.draw.rect(ekran, renk, 
                         (x * BLOK_BOYUT + 2, 
                          y * BLOK_BOYUT + 2,
                          BLOK_BOYUT - 4,
                          BLOK_BOYUT - 4), 2)
    else:
        # Ana blok
        rect = pygame.Rect(x * BLOK_BOYUT + KENAR_KALINLIK, 
                          y * BLOK_BOYUT + KENAR_KALINLIK,
                          BLOK_BOYUT - KENAR_KALINLIK * 2,
                          BLOK_BOYUT - KENAR_KALINLIK * 2)
        
        # Ana renk
        pygame.draw.rect(ekran, renk, rect, border_radius=4)
        
        # İç highlight (parlak kenar)
        highlight = tuple(min(255, int(c * 1.3)) for c in renk)
        pygame.draw.line(ekran, highlight, rect.topleft, rect.topright, 2)
        pygame.draw.line(ekran, highlight, rect.topleft, rect.bottomleft, 2)
        
        # Dış shadow (koyu kenar)
        shadow = tuple(int(c * 0.6) for c in renk)
        pygame.draw.line(ekran, shadow, rect.bottomleft, rect.bottomright, 2)
        pygame.draw.line(ekran, shadow, rect.topright, rect.bottomright, 2)

def tahtayi_ciz(ekran, tahta, parca, skor, seviye):
    # Arka plan
    if ARKAPLAN_VAR:
        ekran.blit(ARKAPLAN_GORUSEL, (0, 0))
    else:
        ekran.fill(SIYAH)
    
    # Oyun alanı için yarı saydam panel
    oyun_alani = pygame.Surface((TAHTA_GENISLIK * BLOK_BOYUT, EKRAN_YUKSEKLIK))
    oyun_alani.set_alpha(220)
    oyun_alani.fill((10, 10, 20))
    ekran.blit(oyun_alani, (0, 0))
    
    # Grid çiz - daha ince ve şık
    for x in range(TAHTA_GENISLIK + 1):
        pygame.draw.line(ekran, GRID_RENK, 
                        (x * BLOK_BOYUT, 0),
                        (x * BLOK_BOYUT, EKRAN_YUKSEKLIK), 1)
    for y in range(TAHTA_YUKSEKLIK + 1):
        pygame.draw.line(ekran, GRID_RENK,
                        (0, y * BLOK_BOYUT),
                        (TAHTA_GENISLIK * BLOK_BOYUT, y * BLOK_BOYUT), 1)
    
    # Tahtadaki blokları çiz
    for y in range(TAHTA_YUKSEKLIK):
        for x in range(TAHTA_GENISLIK):
            if tahta[y][x]:
                blok_ciz(ekran, x, y, RENK_MAP[tahta[y][x]])
    
    # Gölge çiz (parçanın düşeceği yer)
    golge_y = golge_pozisyonunu_bul(tahta, parca)
    if golge_y != parca['y']:
        for y, satir in enumerate(parca['sekil']):
            for x, hucre in enumerate(satir):
                if hucre and golge_y + y >= 0:
                    blok_ciz(ekran, parca['x'] + x, golge_y + y, 
                            GOLGE_MAP[parca['tip']], golge=True)
    
    # Mevcut parçayı çiz
    for y, satir in enumerate(parca['sekil']):
        for x, hucre in enumerate(satir):
            if hucre and parca['y'] + y >= 0:
                blok_ciz(ekran, parca['x'] + x, parca['y'] + y, 
                        RENK_MAP[parca['tip']])
    
    # Sağ panel - yarı saydam
    panel_x = TAHTA_GENISLIK * BLOK_BOYUT
    panel_surface = pygame.Surface((PANEL_GENISLIK, EKRAN_YUKSEKLIK))
    panel_surface.set_alpha(200)
    panel_surface.fill((15, 15, 30))
    ekran.blit(panel_surface, (panel_x, 0))
    
    pygame.draw.line(ekran, YESIL, (panel_x, 0), (panel_x, EKRAN_YUKSEKLIK), 3)
    
    # Yazılar
    font_buyuk = font_yukle(48)
    font_orta = font_yukle(32)
    font_kucuk = font_yukle(20)
    font_mini = font_yukle(16)
    
    # Başlık - renkli ve parlak
    baslik = font_buyuk.render("TETRIS", True, YESIL)
    baslik_rect = baslik.get_rect(center=(panel_x + PANEL_GENISLIK // 2, 40))
    
    # Başlık için glow efekti
    glow = font_buyuk.render("TETRIS", True, (0, 100, 50))
    ekran.blit(glow, (baslik_rect.x + 2, baslik_rect.y + 2))
    ekran.blit(baslik, baslik_rect)
    
    # Skor kutusu
    y_pos = 90
    pygame.draw.rect(ekran, KOYU_GRI, (panel_x + 15, y_pos, 220, 70), border_radius=12)
    pygame.draw.rect(ekran, YESIL, (panel_x + 15, y_pos, 220, 70), 3, border_radius=12)
    
    skor_text = font_kucuk.render("SKOR", True, GRI)
    ekran.blit(skor_text, (panel_x + 25, y_pos + 8))
    skor_deger = font_orta.render(f"{skor}", True, BEYAZ)
    ekran.blit(skor_deger, (panel_x + 25, y_pos + 32))
    
    # Seviye kutusu
    y_pos = 180
    pygame.draw.rect(ekran, KOYU_GRI, (panel_x + 15, y_pos, 220, 70), border_radius=12)
    pygame.draw.rect(ekran, MOR, (panel_x + 15, y_pos, 220, 70), 3, border_radius=12)
    
    seviye_text = font_kucuk.render("SEVİYE", True, GRI)
    ekran.blit(seviye_text, (panel_x + 25, y_pos + 8))
    seviye_deger = font_orta.render(f"{seviye}", True, BEYAZ)
    ekran.blit(seviye_deger, (panel_x + 25, y_pos + 32))
    
    # Kontroller
    y_pos = 290
    pygame.draw.rect(ekran, (15, 15, 25), (panel_x + 15, y_pos, 220, 280), border_radius=12)
    pygame.draw.rect(ekran, MAVI, (panel_x + 15, y_pos, 220, 280), 2, border_radius=12)
    
    kontrollar = [
        ("KONTROLLER", BEYAZ, True),
        ("", BEYAZ, False),
        ("← → : Hareket", GRI, False),
        ("↓ : Hızlı İniş", GRI, False),
        ("↑ : Döndür", GRI, False),
        ("SPACE : Drop", GRI, False),
        ("", BEYAZ, False),
        ("ESC : Çıkış", KIRMIZI, False)
    ]
    
    y_offset = y_pos + 15
    for kontrol, renk, kalin in kontrollar:
        if kalin:
            text = font_kucuk.render(kontrol, True, renk)
        else:
            text = font_mini.render(kontrol, True, renk)
        ekran.blit(text, (panel_x + 25, y_offset))
        y_offset += 32 if kalin else 26

def modern_buton_ciz(ekran, rect, text, renk, hover=False):
    """Modern buton çizimi"""
    # Hover efekti
    if hover:
        # Glow efekti
        glow_rect = rect.inflate(6, 6)
        glow_surface = pygame.Surface((glow_rect.width, glow_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(glow_surface, (*renk, 60), glow_surface.get_rect(), border_radius=15)
        ekran.blit(glow_surface, glow_rect)
        
        pygame.draw.rect(ekran, renk, rect, border_radius=12)
        pygame.draw.rect(ekran, BEYAZ, rect, 3, border_radius=12)
    else:
        pygame.draw.rect(ekran, KOYU_GRI, rect, border_radius=12)
        pygame.draw.rect(ekran, renk, rect, 3, border_radius=12)
    
    # Metin
    font = font_yukle(28)
    text_surface = font.render(text, True, BEYAZ)
    text_rect = text_surface.get_rect(center=rect.center)
    ekran.blit(text_surface, text_rect)

def isim_sor(ekran):
    font_buyuk = font_yukle(64)
    font_orta = font_yukle(36)
    font_kucuk = font_yukle(24)
    isim = ""
    aktif = True
    
    while aktif:
        if ARKAPLAN_VAR:
            ekran.blit(ARKAPLAN_GORUSEL, (0, 0))
            # Koyu overlay
            overlay = pygame.Surface((EKRAN_GENISLIK, EKRAN_YUKSEKLIK))
            overlay.set_alpha(200)
            overlay.fill((10, 10, 20))
            ekran.blit(overlay, (0, 0))
        else:
            ekran.fill(SIYAH)
        
        # Başlık - büyük ve parlak
        baslik = font_buyuk.render("TETRIS", True, YESIL)
        baslik_rect = baslik.get_rect(center=(EKRAN_GENISLIK // 2, 100))
        
        # Glow efekti
        glow = font_buyuk.render("TETRIS", True, (0, 100, 50))
        ekran.blit(glow, (baslik_rect.x + 3, baslik_rect.y + 3))
        ekran.blit(baslik, baslik_rect)
        
        # Soru
        soru = font_orta.render("İsim:", True, BEYAZ)
        soru_rect = soru.get_rect(center=(EKRAN_GENISLIK // 2, 210))
        ekran.blit(soru, soru_rect)
        
        # İsim kutusu - modern ve büyük
        kutu_genislik = 400
        kutu_yukseklik = 70
        kutu_x = EKRAN_GENISLIK // 2 - kutu_genislik // 2
        kutu_y = 270
        
        pygame.draw.rect(ekran, KOYU_GRI, (kutu_x, kutu_y, kutu_genislik, kutu_yukseklik), border_radius=15)
        pygame.draw.rect(ekran, YESIL, (kutu_x, kutu_y, kutu_genislik, kutu_yukseklik), 4, border_radius=15)
        
        # İsim metni
        isim_text = font_orta.render(isim + "|", True, BEYAZ)
        isim_rect = isim_text.get_rect(center=(kutu_x + kutu_genislik // 2, kutu_y + kutu_yukseklik // 2))
        ekran.blit(isim_text, isim_rect)
        
        # Bilgi
        bilgi = font_kucuk.render("ENTER ile başla  •  ESC ile çıkış", True, GRI)
        bilgi_rect = bilgi.get_rect(center=(EKRAN_GENISLIK // 2, 380))
        ekran.blit(bilgi, bilgi_rect)
        
        pygame.display.flip()
        
        for olay in pygame.event.get():
            if olay.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if olay.type == pygame.KEYDOWN:
                if olay.key == pygame.K_RETURN and isim.strip():
                    return isim.strip()
                elif olay.key == pygame.K_BACKSPACE:
                    isim = isim[:-1]
                elif olay.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                elif len(isim) < 15 and olay.unicode.isprintable():
                    isim += olay.unicode

def skor_tablosu_goster(ekran):
    skorlar = skorlari_yukle()
    font_baslik = font_yukle(52)
    font_text = font_yukle(24)
    font_kucuk = font_yukle(20)
    
    aktif = True
    scroll = 0
    
    while aktif:
        if ARKAPLAN_VAR:
            ekran.blit(ARKAPLAN_GORUSEL, (0, 0))
            overlay = pygame.Surface((EKRAN_GENISLIK, EKRAN_YUKSEKLIK))
            overlay.set_alpha(220)
            overlay.fill((10, 10, 20))
            ekran.blit(overlay, (0, 0))
        else:
            ekran.fill(SIYAH)
        
        # Başlık
        baslik = font_baslik.render("SKOR TABLOSU", True, YESIL)
        baslik_rect = baslik.get_rect(center=(EKRAN_GENISLIK // 2, 35))
        
        glow = font_baslik.render("SKOR TABLOSU", True, (0, 100, 50))
        ekran.blit(glow, (baslik_rect.x + 2, baslik_rect.y + 2))
        ekran.blit(baslik, baslik_rect)
        
        # Tablo arka planı
        tablo_rect = pygame.Rect(20, 80, EKRAN_GENISLIK - 40, EKRAN_YUKSEKLIK - 140)
        pygame.draw.rect(ekran, (15, 15, 25), tablo_rect, border_radius=15)
        pygame.draw.rect(ekran, YESIL, tablo_rect, 3, border_radius=15)
        
        # Başlıklar
        y_pos = 95
        basliklar = font_text.render("SIR  İSİM           SKOR    SEVİYE  TARİH", True, BEYAZ)
        ekran.blit(basliklar, (40, y_pos))
        
        pygame.draw.line(ekran, YESIL, (35, y_pos + 30), (EKRAN_GENISLIK - 35, y_pos + 30), 2)
        
        # Skorlar
        y_pos = 140
        max_goster = 13
        
        for i, skor_data in enumerate(skorlar[scroll:scroll + max_goster]):
            if y_pos > EKRAN_YUKSEKLIK - 90:
                break
            
            sira = scroll + i + 1
            
            # Alternatif satır renkleri
            if i % 2 == 0:
                pygame.draw.rect(ekran, (20, 20, 35), (30, y_pos - 5, EKRAN_GENISLIK - 60, 30), border_radius=5)
            
            # İlk 3 sırayı özel renklendir
            if sira == 1:
                renk = (255, 215, 0)  # Altın
            elif sira == 2:
                renk = (192, 192, 192)  # Gümüş
            elif sira == 3:
                renk = (205, 127, 50)  # Bronz
            else:
                renk = BEYAZ
            
            skor_line = f"{sira:2d}.  {skor_data['isim'][:12]:<12} {skor_data['skor']:6d}  {skor_data['seviye']:3d}     {skor_data['tarih']}"
            text = font_kucuk.render(skor_line, True, renk)
            ekran.blit(text, (40, y_pos))
            y_pos += 32
        
        # Bilgi
        bilgi = font_kucuk.render("ESC: Geri  •  ↑↓: Kaydır", True, GRI)
        bilgi_rect = bilgi.get_rect(center=(EKRAN_GENISLIK // 2, EKRAN_YUKSEKLIK - 25))
        ekran.blit(bilgi, bilgi_rect)
        
        pygame.display.flip()
        
        for olay in pygame.event.get():
            if olay.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if olay.type == pygame.KEYDOWN:
                if olay.key == pygame.K_ESCAPE:
                    aktif = False
                elif olay.key == pygame.K_UP:
                    scroll = max(0, scroll - 1)
                elif olay.key == pygame.K_DOWN:
                    scroll = min(len(skorlar) - max_goster, scroll + 1) if len(skorlar) > max_goster else scroll

def oyun_bitti_ekrani(ekran, skor, seviye, oyuncu_isim):
    font_buyuk = font_yukle(68)
    font_orta = font_yukle(38)
    font_kucuk = font_yukle(26)
    
    skor_kaydet(oyuncu_isim, skor, seviye)
    
    aktif = True
    while aktif:
        if ARKAPLAN_VAR:
            ekran.blit(ARKAPLAN_GORUSEL, (0, 0))
            overlay = pygame.Surface((EKRAN_GENISLIK, EKRAN_YUKSEKLIK))
            overlay.set_alpha(220)
            overlay.fill((10, 10, 20))
            ekran.blit(overlay, (0, 0))
        else:
            ekran.fill(SIYAH)
        
        # Oyun bitti mesajı
        game_over = font_buyuk.render("OYUN BİTTİ!", True, KIRMIZI)
        game_over_rect = game_over.get_rect(center=(EKRAN_GENISLIK // 2, 80))
        
        glow = font_buyuk.render("OYUN BİTTİ!", True, (100, 0, 0))
        ekran.blit(glow, (game_over_rect.x + 3, game_over_rect.y + 3))
        ekran.blit(game_over, game_over_rect)
        
        # Skorlar
        skor_text = font_orta.render(f"Final Skoru: {skor}", True, BEYAZ)
        skor_rect = skor_text.get_rect(center=(EKRAN_GENISLIK // 2, 160))
        ekran.blit(skor_text, skor_rect)
        
        seviye_text = font_orta.render(f"Seviye: {seviye}", True, BEYAZ)
        seviye_rect = seviye_text.get_rect(center=(EKRAN_GENISLIK // 2, 205))
        ekran.blit(seviye_text, seviye_rect)
        
        # Butonlar
        mouse_pos = pygame.mouse.get_pos()
        
        buton_genislik = 340
        buton_yukseklik = 65
        buton_x = EKRAN_GENISLIK // 2 - buton_genislik // 2
        
        # Tekrar Dene butonu
        tekrar_rect = pygame.Rect(buton_x, 280, buton_genislik, buton_yukseklik)
        tekrar_hover = tekrar_rect.collidepoint(mouse_pos)
        modern_buton_ciz(ekran, tekrar_rect, "TEKRAR DENE", YESIL, tekrar_hover)
        
        # Skor Tablosu butonu
        skor_rect = pygame.Rect(buton_x, 365, buton_genislik, buton_yukseklik)
        skor_hover = skor_rect.collidepoint(mouse_pos)
        modern_buton_ciz(ekran, skor_rect, "SKOR TABLOSU", MOR, skor_hover)
        
        # Çıkış butonu
        cikis_rect = pygame.Rect(buton_x, 450, buton_genislik, buton_yukseklik)
        cikis_hover = cikis_rect.collidepoint(mouse_pos)
        modern_buton_ciz(ekran, cikis_rect, "ÇIKIŞ", KIRMIZI, cikis_hover)
        
        pygame.display.flip()
        
        for olay in pygame.event.get():
            if olay.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if olay.type == pygame.KEYDOWN:
                if olay.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
            if olay.type == pygame.MOUSEBUTTONDOWN:
                if tekrar_rect.collidepoint(mouse_pos):
                    return True
                elif skor_rect.collidepoint(mouse_pos):
                    skor_tablosu_goster(ekran)
                elif cikis_rect.collidepoint(mouse_pos):
                    pygame.quit()
                    sys.exit()

def oyun_dongusu(ekran, oyuncu_isim):
    saat = pygame.time.Clock()
    
    tahta = [[None] * TAHTA_GENISLIK for _ in range(TAHTA_YUKSEKLIK)]
    mevcut_parca = yeni_parca()
    skor = 0
    seviye = 1
    
    dusus_zamani = 0
    dusus_hizi = 500
    
    sol_basili_sure = 0
    sag_basili_sure = 0
    asagi_basili_sure = 0
    hareket_gecikmesi = 100
    
    oyun_devam = True
    
    while oyun_devam:
        delta_zaman = saat.tick(60)
        dusus_zamani += delta_zaman
        
        tuslar = pygame.key.get_pressed()
        
        # Olay kontrolü
        for olay in pygame.event.get():
            if olay.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if olay.type == pygame.KEYDOWN:
                if olay.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                elif olay.key == pygame.K_UP:
                    yeni_sekil = parca_dondur(mevcut_parca)
                    eski_sekil = mevcut_parca['sekil']
                    mevcut_parca['sekil'] = yeni_sekil
                    if carpismaya_bak(tahta, mevcut_parca):
                        mevcut_parca['sekil'] = eski_sekil
                    else:
                        # Döndürme başarılı, yerdeyse süreyi sıfırla
                        mevcut_parca['yerde_sure'] = 0
                elif olay.key == pygame.K_SPACE:
                    # Hard drop - parçayı anında düşür
                    while not carpismaya_bak(tahta, mevcut_parca, ofset_y=1):
                        mevcut_parca['y'] += 1
                        skor += 2
                    mevcut_parca['yerde'] = True
                    mevcut_parca['yerde_sure'] = YERLESTIRME_SURESI
        
        # Basılı tutma kontrolleri
        if tuslar[pygame.K_LEFT]:
            sol_basili_sure += delta_zaman
            if sol_basili_sure >= hareket_gecikmesi:
                if not carpismaya_bak(tahta, mevcut_parca, ofset_x=-1):
                    mevcut_parca['x'] -= 1
                    # Hareket ettiyse ve yerdeyse süreyi sıfırla
                    if mevcut_parca['yerde']:
                        mevcut_parca['yerde_sure'] = 0
                sol_basili_sure = 0
        else:
            sol_basili_sure = 0
        
        if tuslar[pygame.K_RIGHT]:
            sag_basili_sure += delta_zaman
            if sag_basili_sure >= hareket_gecikmesi:
                if not carpismaya_bak(tahta, mevcut_parca, ofset_x=1):
                    mevcut_parca['x'] += 1
                    if mevcut_parca['yerde']:
                        mevcut_parca['yerde_sure'] = 0
                sag_basili_sure = 0
        else:
            sag_basili_sure = 0
        
        if tuslar[pygame.K_DOWN]:
            asagi_basili_sure += delta_zaman
            if asagi_basili_sure >= 50:
                if not carpismaya_bak(tahta, mevcut_parca, ofset_y=1):
                    mevcut_parca['y'] += 1
                    skor += 1
                    mevcut_parca['yerde'] = False
                    mevcut_parca['yerde_sure'] = 0
                else:
                    mevcut_parca['yerde'] = True
                asagi_basili_sure = 0
        else:
            asagi_basili_sure = 0
        
        # Otomatik düşüş
        if dusus_zamani > dusus_hizi:
            if not carpismaya_bak(tahta, mevcut_parca, ofset_y=1):
                mevcut_parca['y'] += 1
                mevcut_parca['yerde'] = False
                mevcut_parca['yerde_sure'] = 0
            else:
                # Parça yere değdi
                if not mevcut_parca['yerde']:
                    mevcut_parca['yerde'] = True
                    mevcut_parca['yerde_sure'] = 0
                
                # Yerde bekleme süresi
                mevcut_parca['yerde_sure'] += dusus_zamani
                
                # Süre doldu, parçayı yerleştir
                if mevcut_parca['yerde_sure'] >= YERLESTIRME_SURESI:
                    parcayi_yerlestir(tahta, mevcut_parca)
                    
                    # Satırları temizle
                    temizlenen = satirlari_temizle(tahta)
                    if temizlenen:
                        skor += temizlenen * 100
                        seviye = skor // 500 + 1
                        dusus_hizi = max(100, 500 - (seviye - 1) * 50)
                    
                    # Yeni parça
                    mevcut_parca = yeni_parca()
                    
                    # Oyun bitti mi?
                    if carpismaya_bak(tahta, mevcut_parca):
                        oyun_devam = False
            
            dusus_zamani = 0
        
        # Ekranı güncelle
        tahtayi_ciz(ekran, tahta, mevcut_parca, skor, seviye)
        pygame.display.flip()
    
    return oyun_bitti_ekrani(ekran, skor, seviye, oyuncu_isim)

def main():
    ekran = pygame.display.set_mode((EKRAN_GENISLIK, EKRAN_YUKSEKLIK))
    pygame.display.set_caption("Tetris")
    
    oyuncu_isim = isim_sor(ekran)
    
    while True:
        tekrar = oyun_dongusu(ekran, oyuncu_isim)
        if not tekrar:
            break
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()