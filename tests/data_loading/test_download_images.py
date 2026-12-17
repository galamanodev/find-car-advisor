from src.data_loading.download_images import download_all, image_files

LISTING = {
    "id": "yad2-a0jd0mya",
    "model_name": "COROLLA",
    "year": 2019,
    "image_urls": [
        "https://img.yad2.co.il/Pic/202611/15/1_3/o/y2_1.jpeg",
        "https://img.yad2.co.il/Pic/202611/15/1_3/o/y2_2.jpg?w=800",
    ],
}


def test_file_name_says_which_model_year_and_listing_the_image_is_from():
    assert image_files(LISTING) == [
        (LISTING["image_urls"][0], "COROLLA_2019_yad2-a0jd0mya_01.jpeg"),
        (LISTING["image_urls"][1], "COROLLA_2019_yad2-a0jd0mya_02.jpg"),
    ]


def test_images_are_saved_in_one_folder(tmp_path):
    download_all([LISTING], tmp_path, fetch=lambda url: b"image")

    assert sorted(path.name for path in tmp_path.iterdir()) == [
        "COROLLA_2019_yad2-a0jd0mya_01.jpeg",
        "COROLLA_2019_yad2-a0jd0mya_02.jpg",
    ]


def test_image_that_was_already_downloaded_is_not_downloaded_again(tmp_path):
    (tmp_path / "COROLLA_2019_yad2-a0jd0mya_01.jpeg").write_bytes(b"old")
    fetched = []

    download_all([LISTING], tmp_path, fetch=lambda url: fetched.append(url) or b"new")

    assert fetched == [LISTING["image_urls"][1]]
    assert (tmp_path / "COROLLA_2019_yad2-a0jd0mya_01.jpeg").read_bytes() == b"old"
