# Loc Studio · Hoạt hình 2.5D bằng Blender + Python

**Repo chính chủ của Lộc / Loc Studio**, tác giả page **Nhật Ký Sinh Tồn 15 Ngày Của Lộc**.

Nhân vật 2D cắt giấy trong bối cảnh 3D: dựng phòng, vẽ nhân vật, đặt đèn, chuyển camera và ghép phụ đề bằng code. Đây là bộ script Tập 1 + Tập 2 mình đã chia sẻ với cộng đồng, nay có một địa chỉ chính thức để tải, sửa lỗi và phát triển tiếp.

- [Bài chia sẻ gốc trên Facebook](https://www.facebook.com/groups/1385451906420187/permalink/1721260039506037/)
- [Trang tổng hợp công cụ Loc Studio](https://locphat.io.vn/)
- [Báo lỗi / góp ý](https://github.com/nguyquan-gif/loc-studio-2.5d-blender/issues)

Không cần API để tạo nhân vật, texture và dựng cảnh thử. Phần giọng đọc là đầu vào do bạn cung cấp; Fish Audio chỉ là lựa chọn bổ sung.

![Ba cú máy được render từ script Tập 1 trong repo](preview.jpg)

Ảnh thử từ ba shot `s01`, `s08`, `s17`, render local bằng Blender 5.2.2; không phải ảnh tạo bằng dịch vụ AI.

## Có gì trong repo?

| Thành phần | Công dụng |
| --- | --- |
| `2.5D_scripts/blender/make_chars.py` | Vẽ nhân vật và các tư thế, biểu cảm thành PNG trong suốt |
| `2.5D_scripts/blender/make_textures.py` | Tạo texture căn phòng, cửa sổ, màn hình và đồ vật |
| `2.5D_scripts/blender/build_scene.py` | Dựng bối cảnh, vật liệu, ánh sáng và các camera trong Blender |
| `2.5D_scripts/blender/ep1_anim.py`, `ep2_anim.py` | Chuyển động và bố trí camera theo từng tập |
| `2.5D_scripts/tap2/` | Timeline, bảng hướng dẫn, compositor và phụ đề của Tập 2 |
| `2.5D_scripts/tools/whisper_words.py` | Chuyển JSON của Whisper sang schema mà script sử dụng |
| `2.5D_scripts/tools/fish_tts.py` | Tùy chọn tạo lời đọc bằng tài khoản Fish Audio của bạn |

**Đây là mã nguồn mẫu theo hai tập cụ thể, chưa phải ứng dụng một nút bấm.** Không kèm bản thu giọng, nhạc, font Microsoft, file `.blend` hoặc toàn bộ khung hình đã render. Các script tự tạo nhân vật và texture, không tự tạo bản thu giọng.

## Chạy thử không cần giọng đọc

Hướng dẫn dưới đây dùng **Windows + Blender 5.x + Python 3.10 trở lên**. Các script hiện dùng font Segoe UI và Consolas của Windows. macOS/Linux cần sửa đường dẫn font trước; chưa được kiểm thử.

Từ thư mục repo:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
cd 2.5D_scripts
python blender/make_chars.py
python blender/make_textures.py
blender --factory-startup -b --python-exit-code 1 --python blender/build_scene.py
```

Kết quả: `blender/chars/`, `blender/tex/` và `blender/episode.blend`.

Nếu máy chưa nhận lệnh `blender`, dùng đường dẫn đầy đủ, ví dụ:

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" --factory-startup -b --python-exit-code 1 --python blender/build_scene.py
```

Render một ảnh thử, vẫn trong `2.5D_scripts`:

```powershell
$env:SHOTS = "s01"
blender --factory-startup -b blender/episode.blend --python-exit-code 1 --python blender/stills.py
Remove-Item Env:SHOTS
```

Ảnh nằm trong `blender/renders/stills/`. Muốn lấy ảnh của toàn bộ 20 cú máy, chạy lại lệnh render khi không đặt `SHOTS`. Dựng hình có thể mất thời gian và dùng nhiều RAM; không cần render cả phim để kiểm tra cài đặt.

## Xuất phim và phụ đề

Cần thêm **FFmpeg** có trong `PATH`, hỗ trợ `drawtext`, `subtitles`/libass và tùy chọn đọc filter từ file `-/filter_complex`. Cài Whisper riêng nếu cần lấy mốc từng từ:

```powershell
python -m pip install openai-whisper
```

Whisper có thể tải model ở lần chạy đầu, cần mạng, dung lượng đĩa và RAM. Đọc lại transcript tiếng Việt trước khi căn hoạt cảnh.

### Tập 1

Các lệnh tiếp theo đều chạy từ `2.5D_scripts`.

1. Đặt giọng của bạn tại `blender/voice.wav`.
2. Xuất và chuyển transcript:

```powershell
whisper blender/voice.wav --language vi --model small --word_timestamps True --output_format json --output_dir blender
python tools/whisper_words.py blender/voice.json blender/words.json
```

Schema đích:

```json
{"words": [{"word": "Xin", "start": 0.0, "end": 0.3}]}
```

3. Chỉnh `SHOTS`, thời lượng, hoạt cảnh và các mốc chữ cho khớp bản thu của bạn. Bản mẫu Tập 1 dài **34,1 giây**, không tự co giãn theo giọng mới.
4. Render toàn bộ khung hình rồi ghép:

```powershell
blender --factory-startup -b blender/episode.blend -o //frames/f_#### -F PNG -j 2 -a
python blender/make_final.py
```

Đầu ra: `Video_25D_Blender.mp4`. Script mặc định chỉ ghép file `voice.wav` bạn cung cấp, không tự sinh hoặc tải nhạc.

### Tập 2

Tập 2 là mẫu hướng dẫn theo `tap2/script.txt`. Các chỉ số từ trong `GAP_IDX`, `SHOTS`, animation và compositor gắn với kịch bản mẫu; thay lời hoặc cách tách từ thì phải căn lại, không chỉ thay file MP3.

1. Đặt bản thu tại `tap2/tap2.mp3`, lấy mốc và chuyển transcript:

```powershell
whisper tap2/tap2.mp3 --language vi --model small --word_timestamps True --output_format json --output_dir tap2
python tools/whisper_words.py tap2/tap2.json tap2/words.json
python tap2/timeline.py
```

`tap2/words.json` là transcript **gốc**. Script sinh `tap2/build/timeline.json` và `tap2/build/voice_rt.wav` có thêm khoảng nghỉ. Không dùng transcript đã thêm khoảng nghỉ để ghi đè transcript gốc.

2. Tập 2 tái sử dụng hình Tập 1, kể cả nền bảng hướng dẫn: cần có đầy đủ `blender/frames/f_*.png` từ bước render Tập 1, không chỉ ảnh thử.
3. Dựng và render Tập 2:

```powershell
$env:EP = "2"
blender --factory-startup -b --python-exit-code 1 --python blender/build_scene.py
Remove-Item Env:EP
blender --factory-startup -b blender/episode2.blend --python-exit-code 1 --python blender/stills2.py
blender --factory-startup -b blender/episode2.blend -o //frames2/f_#### -F PNG -j 2 -a
python tap2/compose.py
python tap2/make_final.py
```

Đầu ra: `Tap2_Huong_dan_2.5D.mp4`. Âm thanh mặc định lấy từ `tap2/build/voice_rt.wav` để giữ đồng bộ khoảng nghỉ. Đây vẫn là pipeline mẫu; Tập 2 chưa được kiểm chứng end-to-end trên một máy mới.

## Dùng cùng AI viết code

Mở repo trong công cụ AI có quyền đọc/sửa file rồi yêu cầu:

> Đọc README và các script. Giúp tôi chạy thử Tập 1 trước, không gọi API hay tạo giọng. Sau đó giải thích cách đổi nhân vật và căn phòng. Trước khi render cả phim, xuất ảnh thử từng shot. Đừng giả định giọng mới khớp các chỉ số từ của kịch bản mẫu.

## Khóa API và dữ liệu riêng

Không cần API key cho phần dựng hình. Nếu tự chọn Fish Audio, điền khóa của **bạn** vào `2.5D_scripts/.env` theo `.env.example` hoặc đặt biến môi trường. Dịch vụ có thể tính phí; điều khoản giọng đọc do nhà cung cấp quy định. Không chạy API chỉ để thử cài đặt và không nhái giọng người thật khi chưa có sự đồng ý.

`.gitignore` đã loại `.env`, credential phổ biến, audio, `.blend`, khung hình và transcript làm việc. Trước khi push vẫn phải xem `git status` và diff; `.gitignore` không thay thế việc kiểm tra secret.

## Kiểm thử

Từ thư mục gốc repo:

```powershell
python -m unittest discover -s tests -v
python -m compileall -q 2.5D_scripts tests
```

Unit test chỉ kiểm tra bộ chuyển transcript, không chứng minh chất lượng hình hay toàn bộ pipeline. Bản công khai đầu tiên đã chạy tạo nhân vật, texture, dựng scene Tập 1 và render ba shot minh họa trên Windows với Blender 5.2.2; xem giới hạn Tập 2 ở trên. Blender có thể báo cảnh báo hình học/Freestyle và cảnh báo API sẽ thay đổi ở Blender 6.

## Giấy phép và nguồn

Bộ script được phát hành theo [MIT](LICENSE). Bạn được dùng, sửa, chia sẻ và sử dụng thương mại theo điều khoản giấy phép; khi phân phối bản sao hoặc phần đáng kể của code, phải giữ thông báo bản quyền và giấy phép MIT.

Khi giới thiệu lại trên bài viết/video, mong bạn ghi nguồn **Lộc / Loc Studio** và dẫn về repo chính thức này. Đây là đề nghị ghi công khi chia sẻ, không phải điều kiện bổ sung ngoài MIT. Giấy phép repo không cấp quyền đối với giọng đọc, nhạc, font hay tài sản bên thứ ba mà bạn tự đưa vào.

Repo này được chuẩn bị từ gói script gốc của mình, không phải bản fork của repo đăng lại. Bản đầu có bổ sung giấy phép, hướng dẫn cài đặt, bộ chuyển transcript và sửa các đường dẫn dữ liệu từng phụ thuộc thư mục studio riêng.
