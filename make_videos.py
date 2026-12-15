#!/usr/bin/env python3
"""Download images for lambo + ferrari and generate their build.py from the alvarenga template."""
import os, re, urllib.request

REPO = os.path.dirname(os.path.abspath(__file__))

LAMBO = [
    "https://mistralaiblackforestprod.blob.core.windows.net/images/blackforest/d1c7/120a/-b0d/1-4519-a2df-9f3b4b7b2b89/image.jpg?se=2026-12-15T19%3A42%3A37Z&sp=r&sv=2026-02-06&sr=b&skoid=8aae9820-8683-45ec-b557-e441def5aa94&sktid=4fbc1168-2984-4d17-af19-ac5138c2378e&skt=2026-12-15T18%3A42%3A37Z&ske=2026-12-15T19%3A42%3A37Z&sks=b&skv=2026-02-06&sig=awKI9KZXu56D3BKF2BphLA/YdGydHIT98gK/EUAhdN8%3D",
    "https://mistralaiblackforestprod.blob.core.windows.net/images/blackforest/b77e/002c/-6a1/9-4ec0-9151-3b6dc2286222/image.jpg?se=2026-12-15T19%3A42%3A38Z&sp=r&sv=2026-02-06&sr=b&skoid=8aae9820-8683-45ec-b557-e441def5aa94&sktid=4fbc1168-2984-4d17-af19-ac5138c2378e&skt=2026-12-15T18%3A42%3A38Z&ske=2026-12-15T19%3A42%3A38Z&sks=b&skv=2026-02-06&sig=0JWF6yOUU5Xt71ePiLLoU3YiaBYi4WRPyWmQ6ERxEPA%3D",
    "https://mistralaiblackforestprod.blob.core.windows.net/images/blackforest/3365/acd4/-1a7/f-46cf-8bd0-5e700e8933ff/image.jpg?se=2026-12-15T19%3A42%3A38Z&sp=r&sv=2026-02-06&sr=b&skoid=8aae9820-8683-45ec-b557-e441def5aa94&sktid=4fbc1168-2984-4d17-af19-ac5138c2378e&skt=2026-12-15T18%3A42%3A38Z&ske=2026-12-15T19%3A42%3A38Z&sks=b&skv=2026-02-06&sig=%2BYTCTTMfmwjuJmUiGCy/HXEI/3yeO2AEcEymejSunKg%3D",
    "https://mistralaiblackforestprod.blob.core.windows.net/images/blackforest/3f32/9664/-39d/b-44e5-bbde-a8c711bc081a/image.jpg?se=2026-12-15T19%3A42%3A36Z&sp=r&sv=2026-02-06&sr=b&skoid=8aae9820-8683-45ec-b557-e441def5aa94&sktid=4fbc1168-2984-4d17-af19-ac5138c2378e&skt=2026-12-15T18%3A42%3A36Z&ske=2026-12-15T19%3A42%3A36Z&sks=b&skv=2026-02-06&sig=X%2B2%2BMah6bdCc0k/zig68VyhYnQhZ1yq%2B%2BMZkPNzuH0M%3D",
    "https://mistralaiblackforestprod.blob.core.windows.net/images/blackforest/1332/3ead/-a54/1-40ed-a3a1-60d5646c38fd/image.jpg?se=2026-12-15T19%3A42%3A34Z&sp=r&sv=2026-02-06&sr=b&skoid=8aae9820-8683-45ec-b557-e441def5aa94&sktid=4fbc1168-2984-4d17-af19-ac5138c2378e&skt=2026-12-15T18%3A42%3A34Z&ske=2026-12-15T19%3A42%3A34Z&sks=b&skv=2026-02-06&sig=TqRkbCtaE6QYNDA%2BWKiJfqMfZkOlO%2B2RXkYATqWs47A%3D",
    "https://mistralaiblackforestprod.blob.core.windows.net/images/blackforest/88c9/01ad/-c50/9-4015-bae1-f730491841cd/image.jpg?se=2026-12-15T19%3A42%3A49Z&sp=r&sv=2026-02-06&sr=b&skoid=8aae9820-8683-45ec-b557-e441def5aa94&sktid=4fbc1168-2984-4d17-af19-ac5138c2378e&skt=2026-12-15T18%3A42%3A49Z&ske=2026-12-15T19%3A42%3A49Z&sks=b&skv=2026-02-06&sig=NZDe%2BwOCjvbwOuohmVt4cVC%2BDD1zGqcCCxNK6QM/x7k%3D",
    "https://mistralaiblackforestprod.blob.core.windows.net/images/blackforest/52f0/b74d/-785/4-49e7-94f7-c55a1f9fea71/image.jpg?se=2026-12-15T19%3A42%3A52Z&sp=r&sv=2026-02-06&sr=b&skoid=8aae9820-8683-45ec-b557-e441def5aa94&sktid=4fbc1168-2984-4d17-af19-ac5138c2378e&skt=2026-12-15T18%3A42%3A52Z&ske=2026-12-15T19%3A42%3A52Z&sks=b&skv=2026-02-06&sig=9Pj9Ii6SFtGz4H2YZEeqnY%2B2Ig/RGJbuPoNKaMgp/Yw%3D",
    "https://mistralaiblackforestprod.blob.core.windows.net/images/blackforest/380a/bb09/-85d/0-41cd-b61b-3f30786ef7d4/image.jpg?se=2026-12-15T19%3A42%3A51Z&sp=r&sv=2026-02-06&sr=b&skoid=8aae9820-8683-45ec-b557-e441def5aa94&sktid=4fbc1168-2984-4d17-af19-ac5138c2378e&skt=2026-12-15T18%3A42%3A51Z&ske=2026-12-15T19%3A42%3A51Z&sks=b&skv=2026-02-06&sig=8T2Mdrc8HISVZejdxOhcJDqGg0NPIV7ZBGiI/ijA4as%3D",
    "https://mistralaiblackforestprod.blob.core.windows.net/images/blackforest/0200/ddde/-366/3-4033-862b-1299576f684d/image.jpg?se=2026-12-15T19%3A42%3A50Z&sp=r&sv=2026-02-06&sr=b&skoid=8aae9820-8683-45ec-b557-e441def5aa94&sktid=4fbc1168-2984-4d17-af19-ac5138c2378e&skt=2026-12-15T18%3A42%3A50Z&ske=2026-12-15T19%3A42%3A50Z&sks=b&skv=2026-02-06&sig=JZ5Yrh80X3avvEfpHePwPGMyzik0fRDLwfX5X/5j/kU%3D",
    "https://mistralaiblackforestprod.blob.core.windows.net/images/blackforest/f25d/6edc/-410/2-48ff-ac3b-b8dd1193f329/image.jpg?se=2026-12-15T19%3A42%3A53Z&sp=r&sv=2026-02-06&sr=b&skoid=8aae9820-8683-45ec-b557-e441def5aa94&sktid=4fbc1168-2984-4d17-af19-ac5138c2378e&skt=2026-12-15T18%3A42%3A53Z&ske=2026-12-15T19%3A42%3A53Z&sks=b&skv=2026-02-06&sig=o2d8dNgUIjAFCXt9kxfRQ%2BVSqhAQziiDFMiSMbo0TpE%3D",
    "https://mistralaiblackforestprod.blob.core.windows.net/images/blackforest/5e13/83a9/-2cd/d-4db8-9199-e1d72d7de32e/image.jpg?se=2026-12-15T19%3A43%3A01Z&sp=r&sv=2026-02-06&sr=b&skoid=8aae9820-8683-45ec-b557-e441def5aa94&sktid=4fbc1168-2984-4d17-af19-ac5138c2378e&skt=2026-12-15T18%3A43%3A01Z&ske=2026-12-15T19%3A43%3A01Z&sks=b&skv=2026-02-06&sig=oG8BA6h74ecpJ5nnQN2dDpgFT%2BkmqxnzAlE5mRs1vtU%3D",
    "https://mistralaiblackforestprod.blob.core.windows.net/images/blackforest/c2cb/a0b3/-23c/e-4f39-84a4-407cd25211ad/image.jpg?se=2026-12-15T19%3A43%3A01Z&sp=r&sv=2026-02-06&sr=b&skoid=8aae9820-8683-45ec-b557-e441def5aa94&sktid=4fbc1168-2984-4d17-af19-ac5138c2378e&skt=2026-12-15T18%3A43%3A01Z&ske=2026-12-15T19%3A43%3A01Z&sks=b&skv=2026-02-06&sig=zSuig0Zfrk34zFp00P6vNutQG/rIQeoBdQ4ZWwC%2BTFc%3D",
    "https://mistralaiblackforestprod.blob.core.windows.net/images/blackforest/35c7/fd00/-329/1-431b-802a-1bce4d9474a2/image.jpg?se=2026-12-15T19%3A43%3A03Z&sp=r&sv=2026-02-06&sr=b&skoid=8aae9820-8683-45ec-b557-e441def5aa94&sktid=4fbc1168-2984-4d17-af19-ac5138c2378e&skt=2026-12-15T18%3A43%3A03Z&ske=2026-12-15T19%3A43%3A03Z&sks=b&skv=2026-02-06&sig=GlpSqSCGrcLI1u21K6JLQg8bO2DhAiM9xMnZYvD%2BQak%3D",
    "https://mistralaiblackforestprod.blob.core.windows.net/images/blackforest/e806/762f/-cbf/4-407b-b8b1-30fedce4ee07/image.jpg?se=2026-12-15T19%3A43%3A03Z&sp=r&sv=2026-02-06&sr=b&skoid=8aae9820-8683-45ec-b557-e441def5aa94&sktid=4fbc1168-2984-4d17-af19-ac5138c2378e&skt=2026-12-15T18%3A43%3A03Z&ske=2026-12-15T19%3A43%3A03Z&sks=b&skv=2026-02-06&sig=ZvJT6n%2Bp8sCIk6EKZbxv53zia4dkhZVjs%2BUMte5H9uU%3D",
]

FERRARI = [
    "https://mistralaiblackforestprod.blob.core.windows.net/images/blackforest/2cbc/8ebc/-183/2-4aa8-8974-a45573ab93a4/image.jpg?se=2026-12-15T19%3A43%3A16Z&sp=r&sv=2026-02-06&sr=b&skoid=8aae9820-8683-45ec-b557-e441def5aa94&sktid=4fbc1168-2984-4d17-af19-ac5138c2378e&skt=2026-12-15T18%3A43%3A16Z&ske=2026-12-15T19%3A43%3A16Z&sks=b&skv=2026-02-06&sig=/hzPCr9IcwPHGdfBGsI/KC0wkY6KU37V1OaYm6vSrCE%3D",
    "https://mistralaiblackforestprod.blob.core.windows.net/images/blackforest/4f86/80e5/-2be/c-4ed8-94c0-67e610e3b4b5/image.jpg?se=2026-12-15T19%3A43%3A14Z&sp=r&sv=2026-02-06&sr=b&skoid=8aae9820-8683-45ec-b557-e441def5aa94&sktid=4fbc1168-2984-4d17-af19-ac5138c2378e&skt=2026-12-15T18%3A43%3A14Z&ske=2026-12-15T19%3A43%3A14Z&sks=b&skv=2026-02-06&sig=fgnB3p85GzbSgDv0%2BQseFgqEJFjzUHUuSJ1i70uRvnE%3D",
    "https://mistralaiblackforestprod.blob.core.windows.net/images/blackforest/160b/16a8/-c81/0-4ef0-ae93-e1dea05478f6/image.jpg?se=2026-12-15T19%3A43%3A16Z&sp=r&sv=2026-02-06&sr=b&skoid=8aae9820-8683-45ec-b557-e441def5aa94&sktid=4fbc1168-2984-4d17-af19-ac5138c2378e&skt=2026-12-15T18%3A43%3A16Z&ske=2026-12-15T19%3A43%3A16Z&sks=b&skv=2026-02-06&sig=/xZMzGWLWsAzIGBTJvlVJPI%2Brx/Tc%2B2MnTSZykN%2BDwE%3D",
    "https://mistralaiblackforestprod.blob.core.windows.net/images/blackforest/9205/5076/-642/f-48a1-ba6e-dc9ffec47640/image.jpg?se=2026-12-15T19%3A43%3A19Z&sp=r&sv=2026-02-06&sr=b&skoid=8aae9820-8683-45ec-b557-e441def5aa94&sktid=4fbc1168-2984-4d17-af19-ac5138c2378e&skt=2026-12-15T18%3A43%3A19Z&ske=2026-12-15T19%3A43%3A19Z&sks=b&skv=2026-02-06&sig=4jE9Mi1V4y/MRoddTSDcvsBhqnSpqGlZsjgS8vk9ssk%3D",
    "https://mistralaiblackforestprod.blob.core.windows.net/images/blackforest/c002/174d/-b19/d-46a8-990f-1ec32ab3d857/image.jpg?se=2026-12-15T19%3A43%3A14Z&sp=r&sv=2026-02-06&sr=b&skoid=8aae9820-8683-45ec-b557-e441def5aa94&sktid=4fbc1168-2984-4d17-af19-ac5138c2378e&skt=2026-12-15T18%3A43%3A14Z&ske=2026-12-15T19%3A43%3A14Z&sks=b&skv=2026-02-06&sig=kq5%2B1fk/xg1X2EOMcRGu3g1b7WPQ5ys7WJWv0VZdl3Y%3D",
    "https://mistralaiblackforestprod.blob.core.windows.net/images/blackforest/7906/41a7/-c71/0-4cd0-8001-c38d66abe008/image.jpg?se=2026-12-15T19%3A43%3A30Z&sp=r&sv=2026-02-06&sr=b&skoid=8aae9820-8683-45ec-b557-e441def5aa94&sktid=4fbc1168-2984-4d17-af19-ac5138c2378e&skt=2026-12-15T18%3A43%3A30Z&ske=2026-12-15T19%3A43%3A30Z&sks=b&skv=2026-02-06&sig=KsvY8bgm8z/B%2Bzf/Bx1d1qrlim408xAewt9jiASe0yc%3D",
    "https://mistralaiblackforestprod.blob.core.windows.net/images/blackforest/6035/60f2/-bc2/e-487e-b017-52695599b085/image.jpg?se=2026-12-15T19%3A43%3A32Z&sp=r&sv=2026-02-06&sr=b&skoid=8aae9820-8683-45ec-b557-e441def5aa94&sktid=4fbc1168-2984-4d17-af19-ac5138c2378e&skt=2026-12-15T18%3A43%3A32Z&ske=2026-12-15T19%3A43%3A32Z&sks=b&skv=2026-02-06&sig=LGuVPXiP5Fh5kXKT1tVQtPa94owN%2BfN/uWOdqHujulE%3D",
    "https://mistralaiblackforestprod.blob.core.windows.net/images/blackforest/df76/7e07/-7b9/f-4737-9a3e-1b8348627999/image.jpg?se=2026-12-15T19%3A43%3A31Z&sp=r&sv=2026-02-06&sr=b&skoid=8aae9820-8683-45ec-b557-e441def5aa94&sktid=4fbc1168-2984-4d17-af19-ac5138c2378e&skt=2026-12-15T18%3A43%3A31Z&ske=2026-12-15T19%3A43%3A31Z&sks=b&skv=2026-02-06&sig=3BSR3Db/i7PW%2B2mLt9yKjNbrJG0KI9Cdbofxx1BBCwM%3D",
    "https://mistralaiblackforestprod.blob.core.windows.net/images/blackforest/09e7/4447/-816/f-441c-9d2e-525a3b1b8411/image.jpg?se=2026-12-15T19%3A43%3A30Z&sp=r&sv=2026-02-06&sr=b&skoid=8aae9820-8683-45ec-b557-e441def5aa94&sktid=4fbc1168-2984-4d17-af19-ac5138c2378e&skt=2026-12-15T18%3A43%3A30Z&ske=2026-12-15T19%3A43%3A30Z&sks=b&skv=2026-02-06&sig=PL2hmaxxZi1SB19PCTsGApQ4mks63CnFwbJcRNnp1Tk%3D",
    "https://mistralaiblackforestprod.blob.core.windows.net/images/blackforest/5b74/304b/-4b8/2-4af8-a4f4-b8f9143637e7/image.jpg?se=2026-12-15T19%3A43%3A30Z&sp=r&sv=2026-02-06&sr=b&skoid=8aae9820-8683-45ec-b557-e441def5aa94&sktid=4fbc1168-2984-4d17-af19-ac5138c2378e&skt=2026-12-15T18%3A43%3A30Z&ske=2026-12-15T19%3A43%3A30Z&sks=b&skv=2026-02-06&sig=hYNVK0YOY5ct3T55UmvaaN7Ia39V1MeGdVf1PNwwdR8%3D",
    "https://mistralaiblackforestprod.blob.core.windows.net/images/blackforest/223a/2d73/-97d/5-4ff0-9511-9c28eed3a62f/image.jpg?se=2026-12-15T19%3A43%3A46Z&sp=r&sv=2026-02-06&sr=b&skoid=8aae9820-8683-45ec-b557-e441def5aa94&sktid=4fbc1168-2984-4d17-af19-ac5138c2378e&skt=2026-12-15T18%3A43%3A46Z&ske=2026-12-15T19%3A43%3A46Z&sks=b&skv=2026-02-06&sig=mC90aTKS3A4APvs3m1UKeLHOPqZSvrazYE9ioZk9BRE%3D",
    "https://mistralaiblackforestprod.blob.core.windows.net/images/blackforest/e3b5/c2b9/-f78/5-43b2-9dc3-7938a0cdb4f2/image.jpg?se=2026-12-15T19%3A43%3A43Z&sp=r&sv=2026-02-06&sr=b&skoid=8aae9820-8683-45ec-b557-e441def5aa94&sktid=4fbc1168-2984-4d17-af19-ac5138c2378e&skt=2026-12-15T18%3A43%3A43Z&ske=2026-12-15T19%3A43%3A43Z&sks=b&skv=2026-02-06&sig=QIjssUhqojEUABpKeREGj0bkqPqNb/qRIJlfsmpF9KY%3D",
    "https://mistralaiblackforestprod.blob.core.windows.net/images/blackforest/5696/0d2f/-605/b-4ae3-be35-95f7284a6c21/image.jpg?se=2026-12-15T19%3A43%3A43Z&sp=r&sv=2026-02-06&sr=b&skoid=8aae9820-8683-45ec-b557-e441def5aa94&sktid=4fbc1168-2984-4d17-af19-ac5138c2378e&skt=2026-12-15T18%3A43%3A43Z&ske=2026-12-15T19%3A43%3A43Z&sks=b&skv=2026-02-06&sig=cmryv1F4GlMU%2BKs5cXKKmOq6RWkD4gaNZ51DZ65zy6E%3D",
    "https://mistralaiblackforestprod.blob.core.windows.net/images/blackforest/af54/1baa/-c2e/6-46a4-aaec-0447ec54e402/image.jpg?se=2026-12-15T19%3A43%3A43Z&sp=r&sv=2026-02-06&sr=b&skoid=8aae9820-8683-45ec-b557-e441def5aa94&sktid=4fbc1168-2984-4d17-af19-ac5138c2378e&skt=2026-12-15T18%3A43%3A43Z&ske=2026-12-15T19%3A43%3A43Z&sks=b&skv=2026-02-06&sig=cpvZtkMW1HutpcXC/TO4KXYeBQ1Sbl%2BFYK0v%2Bc4ez3I%3D",
]

def download(urls, folder):
    os.makedirs(folder, exist_ok=True)
    for i, u in enumerate(urls, 1):
        urllib.request.urlretrieve(u, f"{folder}/s{i:02d}.jpg")
    print(folder, len(urls), "images ok")

download(LAMBO, "lambo/images")
download(FERRARI, "ferrari/images")

template = open("/tmp/build_template.py").read()

def scenes_block(module_name):
    import importlib.util
    spec = importlib.util.spec_from_file_location(module_name, f"{REPO}/{module_name}/make_tts.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    lines = ["TEXTS = {"]
    for sid, text in mod.SCENES:
        lines.append(f"    {sid!r}: {text!r},")
    lines.append("}")
    return "\n".join(lines)

def make_build(module, mp4, thumb, title_lines, sources_lines, thumb_img, thumb_lines):
    src = template
    src = re.sub(r'TEXTS = \{.*?\n\}', scenes_block(module), src, count=1, flags=re.S)
    src = src.replace('LEAD, TAIL = 0.40, 0.55', 'LEAD, TAIL = 0.50, 0.80')
    src = src.replace('TITLE_D, OUTRO_D, SOURCES_D = 6.0, 4.0, 8.0', 'TITLE_D, OUTRO_D, SOURCES_D = 7.0, 4.0, 9.0')
    src = src.replace('card_png("title.png", [("438 JOURS EN MER", 84), ("L\'histoire vraie de Salvador Alvarenga", 40)])',
                      f'card_png("title.png", {title_lines})')
    src = src.replace('card_png("sources.png", [("Histoire vraie — Salvador Alvarenga, 2012-2014", 34), ("Record de survie en mer : 438 jours", 28)], bold_first=False)',
                      f'card_png("sources.png", {sources_lines}, bold_first=False)')
    src = src.replace('"alvarenga-438-jours.mp4"', f'"{mp4}"')
    src = src.replace('"thumbnail-alvarenga.jpg"', f'"{thumb}"')
    src = src.replace('th = cover(Image.open("images/s01.jpg").convert("RGB"), 1280, 720)',
                      f'th = cover(Image.open("images/{thumb_img}.jpg").convert("RGB"), 1280, 720)')
    src = src.replace('for txt, f, y in [("438 JOURS", f1, 70), ("EN MER", f1, 170), ("Seul. Sans rien. 14 mois.", f2, 300)]:',
                      f'for txt, f, y in {thumb_lines}:')
    open(f"{REPO}/{module}/build.py", "w").write(src)
    print(module, "build.py ok")

make_build(
    "lambo", "lambo-la-vengeance-du-tracteur.mp4", "thumbnail-lambo.jpg",
    '[("LA VENGEANCE DU TRACTEUR", 68), ("Comment Lamborghini est née d\'une insulte", 36)]',
    '[("Lamborghini : fondée en 1963 par Ferruccio Lamborghini", 32), ("Détail de l\'embrayage commun : anecdote rapportée, légende possible", 24)]',
    "s05",
    '[("LA VENGEANCE", f1, 70), ("DU TRACTEUR", f1, 170), ("\\"Va t\'occuper de tes tracteurs.\\"", f2, 300)]',
)
make_build(
    "ferrari", "ferrari-la-guerre-du-mans.mp4", "thumbnail-ferrari.jpg",
    '[("FERRARI CONTRE FORD", 68), ("La guerre des 24 Heures du Mans, 1963-1969", 36)]',
    '[("Ford v Ferrari : 18 M$ refusés en 1963", 32), ("4 victoires consécutives de Ford au Mans, 1966-1969", 24)]',
    "s07",
    '[("FERRARI", f1, 70), ("CONTRE FORD", f1, 170), ("La guerre des milliardaires.", f2, 300)]',
)
