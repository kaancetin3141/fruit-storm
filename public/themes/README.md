# Fruit Storm: meyve temaları

Her tema bir klasördür ve 8 meyve görseli içerir. Hangi temanın açık olduğu ve adlar `config.json` içindedir.

```
public/themes/
├── config.json      aktif tema, tema listesi, mevsimlik meyve adları
├── default/         fr0…fr7.webp: kiraz, limon, yaban mersini, elma, üzüm, portakal, karpuz, muz
├── christmas/       fr0…fr7.webp: şeker elma, lolipop, zencefilli kurabiye, çobanpüskülü, karlı portakal, ağaç, süs topu, şekerleme
├── halloween/       fr0…fr7.webp: bal kabağı, şeker mısırı, iksir, canavar, yarasa, cadı şapkası, şeker yaratık, hayalet
└── valentine/       fr0…fr7.webp: çilek, lolipop, çikolata kalp, ahududu, kiraz, kapkek, kalp şeker, gül
```

Özel parçalar ve engeller bütün temalarda ortaktır: `public/assets/sp/`. Arayüz ikonları: `public/assets/ic/`.
Klasörlerdeki `.png` dosyaları eski çizimlerdir, oyun artık onları kullanmaz.

## Görseller nasıl üretiliyor?

Hepsi `art/` klasöründeki kendi 3B modellerimizden Blender Python ile üretilir (`pip install bpy pillow numpy scikit-image`):

```bash
python art/fruits.py /tmp/ham      # meyveler
python art/props.py /tmp/ham       # özel parçalar, engeller, ikonlar
python art/seasons.py /tmp/ham     # mevsimlik temalar
python art/build.py /tmp/ham public
```

Tek bir görseli yeniden üretmek için adını ekleyin: `python art/fruits.py /tmp/ham fr0`.

## Yeni tema eklemek

1. `public/themes/` altına klasör açın ve `fr0.webp` … `fr7.webp` dosyalarını koyun (256×256, saydam arka plan, ışık sol üstten).
2. `config.json` içindeki `themes` bölümüne `name`, `folder`, `fruits` ve isterseniz `names` ekleyin.
3. Sekiz meyvenin rengi ve silueti birbirinden kolay ayrılmalıdır.

## İkonlar

Metinlerde emoji yerine `[[coin]]` gibi bir işaret yazılır; oyun onu ikona çevirir.
Görsel yüklenemezse meyveler ve parçalar koddan çizilir.
