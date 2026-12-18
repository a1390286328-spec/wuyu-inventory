from PIL import Image, ImageDraw

S = 256
im = Image.new("RGBA", (S, S), (39, 52, 42, 255))
d = ImageDraw.Draw(im)
d.rounded_rectangle((8, 8, 248, 248), radius=42, fill=(43, 59, 46), outline=(177, 138, 74), width=5)
d.rounded_rectangle((24, 78, 232, 207), radius=23, fill=(231, 221, 194), outline=(177, 138, 74), width=7)
d.rounded_rectangle((30, 145, 226, 201), radius=14, fill=(49, 67, 52), outline=(177, 138, 74), width=3)
d.rounded_rectangle((86, 54, 166, 91), radius=10, fill=(231, 221, 194), outline=(177, 138, 74), width=5)
d.rounded_rectangle((42, 59, 78, 83), radius=7, fill=(177, 138, 74), outline=(245, 235, 211), width=3)
d.rounded_rectangle((184, 59, 216, 84), radius=7, fill=(177, 138, 74), outline=(245, 235, 211), width=3)
d.ellipse((72, 91, 184, 203), fill=(177, 138, 74), outline=(245, 235, 211), width=5)
d.ellipse((83, 102, 173, 192), fill=(43, 49, 39), outline=(116, 91, 53), width=5)
d.ellipse((96, 115, 160, 179), fill=(19, 27, 24), outline=(208, 181, 126), width=4)
d.ellipse((111, 126, 137, 152), fill=(91, 103, 83))
d.rounded_rectangle((42, 98, 65, 122), radius=4, fill=(49, 67, 52), outline=(177, 138, 74), width=3)
d.ellipse((190, 112, 207, 129), fill=(177, 138, 74), outline=(245, 235, 211), width=2)
im.save("app_icon.png")
im.save("app_icon.ico", format="ICO", sizes=[(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)])
