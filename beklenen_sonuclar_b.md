Rol B elle hesaplanmış test sonuçları

role_b_test1.txt (Döngü ve Koşullu Atlama Testi)

1 Başlangıçta R0 = 00 , R1 = 03 , R2 = 00 ve R3 = FF yüklenir.
2 1. Tur: R1 (03) R0'a (00) eşit olmadığı için atlama yapılmaz. R2 = 00 + 03 = 03, R1 = 03 + FF = 02 olur ve B008 komutu ile 08 adresine geri atlanır.
3 2. Tur: R2 = 03 + 02 = 05, R1 = 02 + FF = 01 olur ve tekrar 08 adresine atlanır.
4 3. Tur: R2 = 05 + 01 = 06, R1 = 01 + FF = 00 olur ve tekrar 08 adresine atlanır.
5 Döngü Çıkışı: B112 komutunda R1 == R0 (00 == 00) sağlandığı için 12 adresine atlanır.
6 F201 komutu R2 yazmacındaki 06 değerini işaretli onluk biçimde yazdırır: **6**.
7 C000 komutu ile program PC=14 adresinde HALT olarak durur.
8 Son Durum: R0=00, R1=00, R2=06, R3=FF, değişen bellek hücresi yok.

role_b_test2.txt (İkiye Tümleyen Tam Sayı Taşması Testi)

1 R1 = 7F, R2 = 01 yüklenir.
2 5312 komutu R1 + R2 işlemini yapar: 0x7F + 0x01 = 0x80.
3 İki pozitif sayının toplamından negatif bir sonuç çıktığı için izleme (--trace) çıktısında (overflow) uyarısı görünür, ancak program durmadan devam eder.
4 F301 komutu R3 yazmacını yazdırır.
5 C000 komutu ile program PC=08 adresinde HALT olarak durur.
6 Son Durum: R1=7F, R2=01, R3=80, değişen bellek hücresi yok.
