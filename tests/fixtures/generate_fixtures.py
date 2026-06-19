"""Generate test fixture images for logo converter tests."""
from PIL import Image, ImageDraw


def generate_fixtures():
    # Fixture 1: 600x600 px with 500x500 content centered, 50px transparent margin
    img1 = Image.new("RGBA", (600, 600), (0, 0, 0, 0))
    draw1 = ImageDraw.Draw(img1)
    draw1.rectangle([50, 50, 549, 549], fill=(255, 100, 0, 255))
    img1.save("tests/fixtures/logo-600.png")

    # Fixture 2: 500x400 px (non-square, landscape)
    img2 = Image.new("RGBA", (500, 400), (0, 0, 0, 0))
    draw2 = ImageDraw.Draw(img2)
    draw2.rectangle([50, 0, 449, 399], fill=(0, 120, 200, 255))
    img2.save("tests/fixtures/logo-500x400.png")

    # Fixture 3: 512x512 px opaque (no transparency)
    img3 = Image.new("RGBA", (512, 512), (34, 139, 34, 255))
    draw3 = ImageDraw.Draw(img3)
    draw3.ellipse([50, 50, 461, 461], fill=(255, 255, 255, 255))
    img3.save("tests/fixtures/logo-512-opaque.png")

    # Fixture 4: Small 16x16 px image for edge case testing
    img4 = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw4 = ImageDraw.Draw(img4)
    draw4.rectangle([2, 2, 13, 13], fill=(128, 128, 128, 255))
    img4.save("tests/fixtures/logo-16x16.png")

    # Fixture 5: JPG image for JPG input testing
    img5 = Image.new("RGB", (200, 200), (200, 100, 50))
    img5.save("tests/fixtures/logo-test.jpg", "JPEG")


if __name__ == "__main__":
    generate_fixtures()
    print("All fixture images generated successfully.")
