import os
import math
import shutil

ROOT_STORAGE = "/storage/emulated/0"
MB = 1024 * 1024


def clear():
    os.system("clear" if os.name != "nt" else "cls")


def format_size(size):
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size < 1024:
            return f"{size:.2f} {unit}"
        size /= 1024
    return f"{size:.2f} PB"


def scan_files(root):
    files = []

    print("\n🔍 ফোন স্টোরেজ স্ক্যান হচ্ছে...\n")

    skip_folders = [
        "Android/data",
        "Android/obb",
        ".thumbnails"
    ]

    for dirpath, dirnames, filenames in os.walk(root):

        skip = False
        for folder in skip_folders:
            if folder in dirpath:
                skip = True
                break

        if skip:
            continue

        for file in filenames:
            try:
                full_path = os.path.join(dirpath, file)
                size = os.path.getsize(full_path)

                files.append({
                    "name": file,
                    "path": full_path,
                    "size": size
                })

            except:
                pass

    return files


def show_files(files, limit=100):
    print("\n📂 পাওয়া ফাইলসমূহ:\n")

    for i, file in enumerate(files[:limit], start=1):
        print(
            f"{i}. {file['name']} "
            f"({format_size(file['size'])})"
        )

    if len(files) > limit:
        print(f"\n⚠️ প্রথম {limit} টি দেখানো হয়েছে")


def search_files(files, keyword):
    keyword = keyword.lower()

    return [
        f for f in files
        if keyword in f["name"].lower()
    ]


def split_file(file_path, size_mb):
    if not os.path.exists(file_path):
        print("❌ ফাইল পাওয়া যায়নি!")
        return

    chunk_size = int(size_mb * MB)

    if chunk_size <= 0:
        print("❌ ভুল MB!")
        return

    file_name = os.path.basename(file_path)
    file_size = os.path.getsize(file_path)

    total_parts = math.ceil(file_size / chunk_size)

    output_folder = os.path.join(
        os.path.dirname(file_path),
        f"{os.path.splitext(file_name)[0]}_parts"
    )

    os.makedirs(output_folder, exist_ok=True)

    metadata = os.path.join(
        output_folder,
        "file_info.txt"
    )

    with open(metadata, "w", encoding="utf-8") as f:
        f.write(file_name)

    print(f"\n📁 Folder: {output_folder}")
    print(f"📦 Total Parts: {total_parts}")

    with open(file_path, "rb") as f:
        part_num = 1

        while True:
            chunk = f.read(chunk_size)

            if not chunk:
                break

            part_file = os.path.join(
                output_folder,
                f"part{part_num}.bin"
            )

            with open(part_file, "wb") as pf:
                pf.write(chunk)

            progress = (
                part_num / total_parts
            ) * 100

            print(
                f"✅ part{part_num}.bin "
                f"({progress:.1f}%)"
            )

            part_num += 1

    print("\n🎉 Split সম্পন্ন!")


def merge_files(folder_path):
    if not os.path.exists(folder_path):
        print("❌ Folder পাওয়া যায়নি!")
        return

    info = os.path.join(
        folder_path,
        "file_info.txt"
    )

    if not os.path.exists(info):
        print("❌ file_info.txt নেই!")
        return

    with open(info, "r",
              encoding="utf-8") as f:
        original_name = f.read().strip()

    output_file = os.path.join(
        folder_path,
        original_name
    )

    part_files = []

    for file in os.listdir(folder_path):
        if file.startswith("part") and file.endswith(".bin"):
            try:
                num = int(
                    file.replace("part", "")
                    .replace(".bin", "")
                )
                part_files.append((num, file))
            except:
                pass

    part_files.sort()

    if not part_files:
        print("❌ কোনো part পাওয়া যায়নি!")
        return

    print("\n🔄 Merge হচ্ছে...\n")

    with open(output_file, "wb") as out:
        for num, filename in part_files:
            path = os.path.join(
                folder_path,
                filename
            )

            with open(path, "rb") as pf:
                shutil.copyfileobj(
                    pf, out
                )

            progress = (
                num / len(part_files)
            ) * 100

            print(
                f"✅ {filename} "
                f"({progress:.1f}%)"
            )

    print("\n🎉 Merge সম্পন্ন!")
    print(f"📄 File: {output_file}")


def select_file(files):
    while True:
        try:
            num = int(
                input(
                    "\nফাইল নাম্বার দিন: "
                )
            )

            if 1 <= num <= len(files):
                return files[num - 1]

            print("❌ ভুল নাম্বার!")

        except:
            print("❌ সংখ্যা দিন!")


def main():
    files_cache = None

    while True:
        clear()

        print("=" * 45)
        print(" ADVANCED FILE SPLITTER")
        print("=" * 45)
        print("1. ফোন স্ক্যান + Split")
        print("2. Merge")
        print("3. Exit")
        print("=" * 45)

        choice = input(
            "\nOption: "
        ).strip()

        if choice == "1":

            if files_cache is None:
                files_cache = scan_files(
                    ROOT_STORAGE
                )

            print(
                f"\nমোট "
                f"{len(files_cache)} "
                f"ফাইল পাওয়া গেছে"
            )

            search = input(
                "\nSearch name "
                "(Enter=সব): "
            ).strip()

            if search:
                results = search_files(
                    files_cache,
                    search
                )
            else:
                results = files_cache

            if not results:
                print(
                    "❌ কিছু পাওয়া যায়নি!"
                )
                input(
                    "\nEnter চাপুন..."
                )
                continue

            show_files(results)

            selected = select_file(
                results
            )

            print(
                f"\nSelected:\n"
                f"{selected['path']}"
            )

            try:
                mb = float(
                    input(
                        "\nকত MB "
                        "করে ভাগ হবে: "
                    )
                )

                split_file(
                    selected["path"],
                    mb
                )

            except:
                print(
                    "❌ ভুল MB!"
                )

            input(
                "\nEnter চাপুন..."
            )

        elif choice == "2":
            folder = input(
                "\nParts Folder Path: "
            ).strip()

            merge_files(folder)

            input(
                "\nEnter চাপুন..."
            )

        elif choice == "3":
            print("বিদায় 👋")
            break

        else:
            print("❌ ভুল অপশন!")
            input(
                "\nEnter চাপুন..."
            )


if __name__ == "__main__":
    main()
