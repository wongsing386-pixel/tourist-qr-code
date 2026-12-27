import os
import re
import sqlite3
import urllib.parse
from datetime import datetime, timezone

import supabase_client

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
UPLOADS_DIR = os.path.join(BASE_DIR, "uploads")
DB_PATH = os.path.join(DATA_DIR, "places.db")

SAMPLE_PLACES = [
    {
        "slug": "pu-kaeng-waterfall",
        "name_th": "อุทยานแห่งชาติน้ำตกปูแกง",
        "name_en": "Pu Kaeng Waterfall (Doi Luang National Park)",
        "category_th": "ธรรมชาติและน้ำตก",
        "category_en": "Nature & Waterfall",
        "summary_th": "น้ำตกหินปูน 9 ชั้นอันร่มรื่นในเขตอุทยานแห่งชาติดอยหลวง อำเภอพาน จังหวัดเชียงราย พร้อมถ้ำหินปูนและลานกางเต็นท์",
        "summary_en": "A scenic 9-tier limestone waterfall inside Doi Luang National Park, Phan District, Chiang Rai, featuring nature trails, limestone caves, and camping grounds.",
        "description_th": (
            "น้ำตกปูแกง (หน่วยพิทักษ์อุทยานแห่งชาติดอยหลวงที่ ดล.1) เป็นน้ำตกหินปูนขนาดกลางที่มีความงดงามตามธรรมชาติ "
            "มีทั้งหมด 9 ชั้น แต่ละชั้นห่างกันประมาณ 100 เมตร น้ำใสสะอาดและไม่ลึกมาก นักท่องเที่ยวสามารถลงเล่นน้ำและเดินศึกษาธรรมชาติได้\n\n"
            "ภายในบริเวณยังมีถ้ำหินปูนขนาดเล็ก-กลางให้เข้าชม รวมถึงเส้นทางเดินป่า ลานกางเต็นท์ และสิ่งอำนวยความสะดวกของอุทยานฯ "
            "เหมาะสำหรับการมาพักผ่อนแบบครอบครัวและผู้ที่รักธรรมชาติ"
        ),
        "description_en": (
            "Pu Kaeng Waterfall (Doi Luang National Park Ranger Station DL.1) is a picturesque limestone waterfall "
            "featuring 9 distinct tiers spaced roughly 100 meters apart. Its clear, shallow pools make it popular for swimming "
            "and relaxing amidst lush forest.\n\n"
            "Visitors can also explore nearby limestone caves, walk shaded nature trails, or camp at the park's designated "
            "camping area with basic visitor facilities."
        ),
        "address_th": "ตำบลแม่เย็น อำเภอพาน จังหวัดเชียงราย 57280",
        "address_en": "Mae Yen Subdistrict, Phan District, Chiang Rai 57280, Thailand",
        "hours_th": "เปิดทุกวัน 08:00 – 16:30 น.",
        "hours_en": "Daily 08:00 AM – 04:30 PM",
        "fee_th": "คนไทย ผู้ใหญ่ 20 บาท / เด็ก 10 บาท | ต่างชาติ ผู้ใหญ่ 100 บาท / เด็ก 50 บาท",
        "fee_en": "Thai: Adult 20 THB / Child 10 THB | Foreigner: Adult 100 THB / Child 50 THB",
        "latitude": 19.4422,
        "longitude": 99.6964,
        "images": [
            {
                "image_url": "/static/samples/pu-kaeng-1.svg",
                "caption_th": "สายน้ำตกหินปูน 9 ชั้น ท่ามกลางป่าเขียวขจี",
                "caption_en": "9-tier limestone waterfall surrounded by lush forest",
            },
            {
                "image_url": "/static/samples/pu-kaeng-2.svg",
                "caption_th": "เส้นทางศึกษาธรรมชาติและจุดพักผ่อน",
                "caption_en": "Nature trail and visitor rest area",
            },
        ],
    },
    {
        "slug": "chi-kong-shrine",
        "name_th": "ศาลเจ้าจี้กง (หน่ำพิ้งฮง)",
        "name_en": "Chi Kong Shrine (Nam Phing Hong)",
        "category_th": "วัดและศาลเจ้า",
        "category_en": "Temple & Shrine",
        "summary_th": "ศาลเจ้าสถาปัตยกรรมจีนโบราณท่ามกลางขุนเขา โดดเด่นด้วยเสาสีแดงและองค์พระอรหันต์จี้กงหล่อทองสำริดสูง 8.8 เมตร",
        "summary_en": "A serene Chinese-style shrine nestled among mountains, featuring iconic red pillars and an 8.8-meter bronze statue of Master Ji Gong.",
        "description_th": (
            "ศาลเจ้าจี้กง หน่ำพิ้งฮง (คุณธรรมสถานหน่ำพิ้งจียิ้งเกาะ) ตั้งอยู่ท่ามกลางหุบเขาและธรรมชาติอันเงียบสงบในอำเภอพาน จังหวัดเชียงราย "
            "โดดเด่นด้วยสถาปัตยกรรมจีนโบราณ ซุ้มประตูและเสาสีแดงขนาดใหญ่ตลอดทางเดินขึ้นสู่ตัวศาล\n\n"
            "จุดเด่นสำคัญคือองค์พระอรหันต์จี้กงองค์ใหญ่ที่หล่อด้วยทองสำริด สูง 8.8 เมตร ประดิษฐานอยู่ด้านบน "
            "พร้อมวิวทิวทัศน์ภูเขาโดยรอบที่สวยงาม เหมาะแก่การมาสักการะขอพรและถ่ายภาพ"
        ),
        "description_en": (
            "Chi Kong Shrine (Nam Phing Hong) is a tranquil Chinese-architecture shrine set amidst the mountains of "
            "Phan District, Chiang Rai. Visitors are welcomed by grand red pillars and traditional ornate gates leading up the hillside.\n\n"
            "At the upper terrace stands an impressive 8.8-meter bronze statue of Arahant Ji Gong overlooking the surrounding "
            "mountain valley, making it a peaceful destination for worship and sightseeing."
        ),
        "address_th": "หมู่ 15 บ้านวังชมภู ตำบลม่วงคำ อำเภอพาน จังหวัดเชียงราย 57120",
        "address_en": "Moo 15, Ban Wang Chomphu, Muang Kham Subdistrict, Phan District, Chiang Rai 57120",
        "hours_th": "เปิดทุกวัน 08:30 – 16:30 น.",
        "hours_en": "Daily 08:30 AM – 04:30 PM",
        "fee_th": "เข้าชมฟรี (ร่วมทำบุญตามศรัทธา)",
        "fee_en": "Free admission (donations welcome)",
        "latitude": 19.4862,
        "longitude": 99.7285,
        "images": [
            {
                "image_url": "/static/samples/chi-kong-1.svg",
                "caption_th": "ศาลเจ้าสถาปัตยกรรมจีนและองค์พระอรหันต์จี้กง",
                "caption_en": "Traditional Chinese shrine architecture and Ji Gong statue",
            },
            {
                "image_url": "/static/samples/chi-kong-2.svg",
                "caption_th": "เสาสีแดงและทิวทัศน์ขุนเขารอบศาลเจ้า",
                "caption_en": "Red pillars and mountain scenery around the shrine",
            },
        ],
    },
    {
        "slug": "wat-phra-that-chom-wae",
        "name_th": "วัดพระธาตุจอมแว่",
        "name_en": "Wat Phra That Chom Wae",
        "category_th": "วัดและโบราณสถาน",
        "category_en": "Temple & Heritage",
        "summary_th": "ปูชนียสถานคู่บ้านคู่เมืองพาน 1 ในพระธาตุ 9 จอมของเชียงราย บนเนินเขาที่มองเห็นทิวทัศน์เมืองพาน",
        "summary_en": "One of Chiang Rai's sacred Nine Chom pagodas, perched on a hilltop overlooking Phan District.",
        "description_th": (
            "วัดพระธาตุจอมแว่เป็นปูชนียสถานเก่าแก่คู่บ้านคู่เมืองอำเภอพาน และเป็น 1 ในพระธาตุ 9 จอมของจังหวัดเชียงราย "
            "สร้างขึ้นในสมัยพญางำเมือง เจ้าเมืองภูกามยาว ราวปี พ.ศ. 1837 คำว่า 'แว่' ในภาษาเหนือแปลว่า 'แวะ' "
            "มีความเชื่อว่าหากใครได้แวะมากราบไหว้จะแคล้วคลาดปลอดภัยและเป็นสิริมงคล\n\n"
            "🎨 ข้อมูลอ้างอิงสำหรับศิลปิน:\n"
            "• จุดเด่นทางสายตา: องค์เจดีย์ทรงล้านนาสีทองอร่ามตัดกับท้องฟ้าและแนวทิวเขารอบเมืองพาน\n"
            "• โทนสีและแสง: สีทองเปล่งประกาย (Gold/Ochre) ตัดกับสีครามของท้องฟ้าและสีเขียวเข้มของต้นไม้ แสงช่วงเช้าหรือเย็นก่อนพระอาทิตย์ตกจะให้เงาทอดยาวและขับสีทองของพระธาตุได้งดงามที่สุด"
        ),
        "description_en": (
            "Wat Phra That Chom Wae is an ancient landmark of Phan District and one of Chiang Rai's revered Nine Chom pagodas, "
            "dating back to King Ngam Mueang around 1294 CE. In Northern Thai dialect, 'Wae' means 'to stop by,' symbolizing safe journeys.\n\n"
            "🎨 Artist Reference Notes:\n"
            "• Visual Focus: Golden Lanna-style chedi rising above the hillside against wide mountain horizons.\n"
            "• Palette & Light: Warm gold/ochre tones contrasting with sky blue and deep forest greens; golden-hour sunlight enhances the metallic luster."
        ),
        "address_th": "ตำบลเมืองพาน อำเภอพาน จังหวัดเชียงราย 57120",
        "address_en": "Mueang Phan Subdistrict, Phan District, Chiang Rai 57120",
        "hours_th": "เปิดทุกวัน 06:00 – 18:00 น.",
        "hours_en": "Daily 06:00 AM – 06:00 PM",
        "fee_th": "เข้าชมฟรี",
        "fee_en": "Free admission",
        "latitude": 19.568868,
        "longitude": 99.741580,
        "images": [
            {
                "image_url": "/static/samples/chom-wae.svg",
                "caption_th": "องค์พระธาตุจอมแว่สีทองบนเนินเขา",
                "caption_en": "Golden Phra That Chom Wae chedi on the hilltop",
            }
        ],
    },
    {
        "slug": "wat-huai-sai-khao",
        "name_th": "วัดห้วยทรายขาว (วัดทรายขาว)",
        "name_en": "Wat Huai Sai Khao (Wat Sai Khao)",
        "category_th": "วัดและพุทธศิลป์",
        "category_en": "Temple & Buddhist Art",
        "summary_th": "วัดริมถนนพหลโยธินที่โดดเด่นด้วยงานพุทธศิลป์ร่วมสมัยและประติมากรรมปูนปั้นสีสันสดใสวิจิตรตระการตา",
        "summary_en": "A vibrant roadside temple along Phahonyothin Road famed for its colorful contemporary Buddhist art and intricate stucco reliefs.",
        "description_th": (
            "วัดห้วยทรายขาวตั้งอยู่ริมถนนพหลโยธิน ตำบลทรายขาว อำเภอพาน เป็นวัดที่มีเอกลักษณ์โดดเด่นด้านงานพุทธศิลป์ร่วมสมัย "
            "ทั้งซุ้มประตู อุโบสถ และประติมากรรมปูนปั้นที่ผสมผสานลวดลายอันวิจิตรและสีสันสดใสสะดุดตาผู้สัญจรผ่านไปมา\n\n"
            "🎨 ข้อมูลอ้างอิงสำหรับศิลปิน:\n"
            "• จุดเด่นทางสายตา: ลวดลายปูนปั้นสามมิติ ซุ้มประตู และหลังคาซ้อนชั้นที่มีรายละเอียดประณีต\n"
            "• โทนสีและองค์ประกอบ: สีสดตัดกันชัดเจน (แดงชาด ทอง เขียวมรกต ขาว) เหมาะกับงานวาดที่เน้นรายละเอียดลวดลายไทย-ร่วมสมัยและความจัดจ้านของสี"
        ),
        "description_en": (
            "Located along Phahonyothin Road in Sai Khao Subdistrict, Wat Huai Sai Khao stands out for its striking contemporary "
            "Buddhist architecture, ornate gates, and richly detailed stucco sculptures.\n\n"
            "🎨 Artist Reference Notes:\n"
            "• Visual Focus: High-relief stucco motifs, layered temple roofs, and intricate decorative guardians.\n"
            "• Palette & Composition: Bold, saturated colors (vermilion, gold, emerald, crisp white) ideal for detailed architectural illustration."
        ),
        "address_th": "ตำบลทรายขาว อำเภอพาน จังหวัดเชียงราย 57120",
        "address_en": "Sai Khao Subdistrict, Phan District, Chiang Rai 57120",
        "hours_th": "เปิดทุกวัน 07:00 – 17:30 น.",
        "hours_en": "Daily 07:00 AM – 05:30 PM",
        "fee_th": "เข้าชมฟรี",
        "fee_en": "Free admission",
        "latitude": 19.641967,
        "longitude": 99.739500,
        "images": [
            {
                "image_url": "/static/samples/huai-sai-khao.svg",
                "caption_th": "งานพุทธศิลป์และสถาปัตยกรรมสีสันสดใส",
                "caption_en": "Vibrant contemporary temple architecture",
            }
        ],
    },
    {
        "slug": "huai-sai-khao-hot-spring",
        "name_th": "บ่อน้ำร้อนห้วยทรายขาว",
        "name_en": "Huai Sai Khao Hot Spring",
        "category_th": "ธรรมชาติและสุขภาพ",
        "category_en": "Nature & Wellness",
        "summary_th": "แหล่งท่องเที่ยวเชิงสุขภาพธรรมชาติ ริมถนนพหลโยธิน เหมาะสำหรับแวะแช่เท้าผ่อนคลายท่ามกลางบรรยากาศไอน้ำอุ่น",
        "summary_en": "A relaxing natural mineral hot spring along Phahonyothin Road, popular for soothing foot baths and misty morning views.",
        "description_th": (
            "บ่อน้ำร้อนห้วยทรายขาวตั้งอยู่บริเวณตำบลทรายขาว อำเภอพาน เป็นน้ำพุร้อนธรรมชาติที่มีแร่ธาตุและอุณหภูมิอุ่นสบาย "
            "นักท่องเที่ยวนิยมแวะพักผ่อนแช่เท้าเพื่อคลายความเมื่อยล้าจากการเดินทาง ท่ามกลางสวนและต้นไม้ร่มรื่น\n\n"
            "🎨 ข้อมูลอ้างอิงสำหรับศิลปิน:\n"
            "• จุดเด่นทางสายตา: ไอน้ำอุ่นที่ลอยเอื่อยเหนือผิวน้ำสีฟ้าใส ตัดกับแนวโขดหินและต้นไม้สีเขียวรอบสระ\n"
            "• โทนสีและบรรยากาศ: แสงนุ่มนวลฟุ้ง (Soft Atmospheric Mist) โทนสีฟ้าอมเขียวและสีหินธรรมชาติ เหมาะกับภาพสีน้ำหรือภาพบรรยากาศยามเช้า"
        ),
        "description_en": (
            "Huai Sai Khao Hot Spring in Sai Khao Subdistrict offers natural mineral-rich thermal waters where travelers stop "
            "to soak their feet and unwind amidst shaded gardens.\n\n"
            "🎨 Artist Reference Notes:\n"
            "• Visual Focus: Gentle rising steam over clear turquoise-tinted water framed by natural stones and foliage.\n"
            "• Palette & Mood: Soft atmospheric mist, cool aqua water against warm stone textures—ideal for watercolor or morning light studies."
        ),
        "address_th": "ตำบลทรายขาว อำเภอพาน จังหวัดเชียงราย 57120",
        "address_en": "Sai Khao Subdistrict, Phan District, Chiang Rai 57120",
        "hours_th": "เปิดทุกวัน 07:00 – 18:00 น.",
        "hours_en": "Daily 07:00 AM – 06:00 PM",
        "fee_th": "เข้าชมฟรี (มีค่าบริการพื้นที่ส่วนบุคคล/ห้องอาบน้ำเพิ่มเติมตามจุด)",
        "fee_en": "Free entry (optional private bath fees apply)",
        "latitude": 19.675565,
        "longitude": 99.740066,
        "images": [
            {
                "image_url": "/static/samples/hot-spring.svg",
                "caption_th": "บ่อน้ำพุร้อนธรรมชาติและไอน้ำอุ่น",
                "caption_en": "Natural thermal spring with rising mist",
            }
        ],
    },
    {
        "slug": "wat-rong-lot-museum",
        "name_th": "วัดร้องหลอด (พิพิธภัณฑ์บ้านโบราณ)",
        "name_en": "Wat Rong Lot (Ancient Lanna House Museum)",
        "category_th": "วัฒนธรรมและแหล่งเรียนรู้",
        "category_en": "Culture & Heritage Museum",
        "summary_th": "ศูนย์การเรียนรู้วิถีชีวิตและภูมิปัญญาล้านนา ชมเรือนไม้โบราณภาคเหนือและเครื่องใช้พื้นบ้านในอดีต",
        "summary_en": "A Lanna cultural learning center featuring a traditional Northern Thai wooden house and preserved local heritage artifacts.",
        "description_th": (
            "วัดร้องหลอดตั้งอยู่ในตำบลเมืองพาน เป็นชุมชนท่องเที่ยวเชิงวัฒนธรรมที่มี 'พิพิธภัณฑ์บ้านโบราณ' "
            "เรือนไม้สักทรงล้านนาที่รวบรวมเครื่องมือทำมาหากิน เครื่องจักสาน และข้าวของเครื่องใช้ในวิถีชีวิตชาวเหนือในอดีต "
            "เพื่อให้คนรุ่นใหม่และนักท่องเที่ยวได้เรียนรู้รากเหง้าท้องถิ่น\n\n"
            "🎨 ข้อมูลอ้างอิงสำหรับศิลปิน:\n"
            "• จุดเด่นทางสายตา: สถาปัตยกรรมเรือนไม้โบราณ หลังคาจั่วล้านนา หน้าต่างไม้ และลวดลายพื้นผิวไม้เก่า\n"
            "• โทนสีและพื้นผิว: โทนสีเอิร์ธโทนอบอุ่น (น้ำตาลไม้สัก สีดินเผา สีผ้าทอพื้นเมือง) เน้นแสงเงาที่ส่องผ่านระเบียงไม้และวิถีชีวิตชุมชน"
        ),
        "description_en": (
            "Wat Rong Lot in Mueang Phan Subdistrict hosts the Ancient House Museum, a preserved Northern Thai teakwood house "
            "displaying traditional farming tools, woven crafts, and everyday Lanna household artifacts.\n\n"
            "🎨 Artist Reference Notes:\n"
            "• Visual Focus: Traditional Lanna gable roofs, weathered teakwood planks, carved wooden shutters, and folk artifacts.\n"
            "• Palette & Texture: Warm earth tones (aged teak brown, terracotta, woven natural fibers) with rich chiaroscuro porch lighting."
        ),
        "address_th": "ตำบลเมืองพาน อำเภอพาน จังหวัดเชียงราย 57120",
        "address_en": "Mueang Phan Subdistrict, Phan District, Chiang Rai 57120",
        "hours_th": "เปิดทุกวัน 08:30 – 16:30 น.",
        "hours_en": "Daily 08:30 AM – 04:30 PM",
        "fee_th": "เข้าชมฟรี",
        "fee_en": "Free admission",
        "latitude": 19.552360,
        "longitude": 99.762500,
        "images": [
            {
                "image_url": "/static/samples/rong-lot.svg",
                "caption_th": "เรือนไม้โบราณล้านนา วัดร้องหลอด",
                "caption_en": "Traditional Lanna wooden house at Wat Rong Lot",
            }
        ],
    },
    {
        "slug": "tham-pha-khong",
        "name_th": "ถ้ำผาโขง (ถ้ำน้ำลอด)",
        "name_en": "Tham Pha Khong (Tham Nam Lot)",
        "category_th": "ธรรมชาติและถ้ำ",
        "category_en": "Nature & Cave",
        "summary_th": "ถ้ำหินปูนโบราณขนาดใหญ่ในเขตอุทยานแห่งชาติดอยหลวง มีหินงอกหินย้อยและธารน้ำไหลผ่านตลอดปี เดินทะลุอีกฝั่งได้",
        "summary_en": "A grand ancient limestone cave in Doi Luang National Park with stalactites, stalagmites, and a year-round stream flowing through.",
        "description_th": (
            "ถ้ำผาโขง หรือที่ชาวบ้านเรียกว่า 'ถ้ำน้ำลอด' ตั้งอยู่ที่บ้านปางเกาะทราย หมู่ 6 ตำบลป่าหุ่ง อำเภอพาน "
            "อยู่ในเขตอุทยานแห่งชาติดอยหลวง เป็นถ้ำหินปูนโบราณขนาดใหญ่ที่มีโพรงกว้าง ภายในมีหินงอกหินย้อยงดงาม "
            "และมีลำธารน้ำใสไหลผ่านตลอดปี สามารถเดินลอดทะลุออกไปยังอีกฝั่งหนึ่งของภูเขาได้\n\n"
            "🎨 ข้อมูลอ้างอิงสำหรับศิลปิน:\n"
            "• จุดเด่นทางสายตา: โพรงถ้ำหินปูนขนาดใหญ่ หน้าผาสูงชัน แสงธรรมชาติที่ส่องลอดปากถ้ำกระทบผิวน้ำและหินงอกหินย้อย\n"
            "• โทนสีและแสง: แสงเงาคอนทราสต์จัด (Chiaroscuro) โทนสีหินเทา-น้ำตาลตัดกับเงาสะท้อนสีฟ้าอมเขียวของสายน้ำ"
        ),
        "description_en": (
            "Tham Pha Khong (locally known as Tham Nam Lot) is located at Ban Pang Ko Sai, Pa Hung Subdistrict, Phan District, "
            "within Doi Luang National Park. This ancient limestone cavern features dramatic stalactites and a clear stream running year-round.\n\n"
            "🎨 Artist Reference Notes:\n"
            "• Visual Focus: Towering limestone cliffs, cavern arches, and shafts of daylight reflecting off the stream.\n"
            "• Palette & Light: Strong chiaroscuro contrast between deep slate rock shadows and cool turquoise water reflections."
        ),
        "address_th": "บ้านปางเกาะทราย หมู่ 6 ตำบลป่าหุ่ง อำเภอพาน จังหวัดเชียงราย 57120",
        "address_en": "Ban Pang Ko Sai, Moo 6, Pa Hung Subdistrict, Phan District, Chiang Rai 57120",
        "hours_th": "เปิดทุกวัน 08:00 – 16:30 น. (แนะนำเตรียมไฟฉาย)",
        "hours_en": "Daily 08:00 AM – 04:30 PM (flashlight recommended)",
        "fee_th": "เข้าชมฟรี",
        "fee_en": "Free admission",
        "latitude": 19.5550,
        "longitude": 99.6450,
        "images": [
            {
                "image_url": "/static/samples/pha-khong.svg",
                "caption_th": "ปากถ้ำผาโขงและธารน้ำลอด",
                "caption_en": "Tham Pha Khong cavern entrance and stream",
            }
        ],
    },
    {
        "slug": "huai-pa-sit-reservoir",
        "name_th": "อ่างเก็บน้ำห้วยป่าสิทธิ์",
        "name_en": "Huai Pa Sit Reservoir",
        "category_th": "ธรรมชาติและอ่างเก็บน้ำ",
        "category_en": "Nature & Reservoir",
        "summary_th": "อ่างเก็บน้ำกลางหุบเขาในตำบลป่าหุ่ง บรรยากาศเงียบสงบ ลมเย็น เหมาะแก่การชมวิวพระอาทิตย์ตกและวาดภาพทิวทัศน์",
        "summary_en": "A tranquil mountain-ringed reservoir in Pa Hung Subdistrict offering cool breezes, calm reflections, and scenic sunset views.",
        "description_th": (
            "อ่างเก็บน้ำห้วยป่าสิทธิ์ (หรืออ่างเก็บน้ำห้วยป่าสิก) เป็นแหล่งน้ำสำคัญของชุมชนในตำบลป่าหุ่ง อำเภอพาน "
            "อยู่โซนเดียวกับเส้นทางไปถ้ำผาโขง โอบล้อมด้วยทิวเขาและป่าไม้เขียวขจี บรรยากาศเงียบสงบเหมาะแก่การมาพักผ่อนรับลมเย็นและชมวิวธรรมชาติ\n\n"
            "🎨 ข้อมูลอ้างอิงสำหรับศิลปิน:\n"
            "• จุดเด่นทางสายตา: ผืนน้ำกว้างที่สะท้อนเงาภูเขาและก้อนเมฆ พร้อมแนวสันอ่างและทิวไม้ริมฝั่ง\n"
            "• โทนสีและบรรยากาศ: ภาพทิวทัศน์แนวนอน (Landscape) โทนสีฟ้า-เขียว-ทองยามเย็น ให้ความรู้สึกสงบและโล่งกว้าง"
        ),
        "description_en": (
            "Huai Pa Sit Reservoir in Pa Hung Subdistrict serves local agriculture while offering a peaceful lakeside retreat "
            "surrounded by forested hills near the Tham Pha Khong route.\n\n"
            "🎨 Artist Reference Notes:\n"
            "• Visual Focus: Wide mirror-like water reflecting surrounding hills and clouds.\n"
            "• Palette & Mood: Expansive landscape composition with serene blues, forest greens, and warm sunset reflections."
        ),
        "address_th": "ตำบลป่าหุ่ง อำเภอพาน จังหวัดเชียงราย 57120",
        "address_en": "Pa Hung Subdistrict, Phan District, Chiang Rai 57120",
        "hours_th": "เปิดเข้าชมได้ตลอดวัน (แนะนำช่วงเช้าหรือเย็น)",
        "hours_en": "Open all day (best at sunrise or sunset)",
        "fee_th": "เข้าชมฟรี",
        "fee_en": "Free admission",
        "latitude": 19.5620,
        "longitude": 99.6720,
        "images": [
            {
                "image_url": "/static/samples/huai-pa-sit.svg",
                "caption_th": "ทิวทัศน์อ่างเก็บน้ำห้วยป่าสิทธิ์",
                "caption_en": "Scenic view of Huai Pa Sit Reservoir",
            }
        ],
    },
    {
        "slug": "wat-phra-that-chom-chaeng",
        "name_th": "วัดพระธาตุจอมแจ้ง (อ.พาน)",
        "name_en": "Wat Phra That Chom Chaeng (Phan)",
        "category_th": "วัดและโบราณสถาน",
        "category_en": "Temple & Heritage",
        "summary_th": "วัดบนยอดดอยป่าซางที่สูงที่สุดในอำเภอพาน (~1,350 ฟุต) ครูบาเจ้าศรีวิชัยเคยมาบูรณะ พร้อมจุดชมวิว 360 องศา",
        "summary_en": "Perched atop Doi Pa Sang—the highest temple in Phan District—restored by Kruba Srivichai in 1929 with 360-degree valley views.",
        "description_th": (
            "วัดพระธาตุจอมแจ้งตั้งอยู่บนยอดดอยป่าซาง บ้านร่องบอน หมู่ 12 ตำบลม่วงคำ อำเภอพาน ถือเป็นวัดที่ตั้งอยู่สูงที่สุดในอำเภอพาน "
            "(ประมาณ 1,350 ฟุตจากระดับน้ำทะเล) ภายในองค์พระธาตุบรรจุพระบรมสารีริกธาตุ และเป็นวัดโบราณที่ครูบาเจ้าศรีวิชัยเคยมาเป็นประธานบูรณะเมื่อปี พ.ศ. 2472 "
            "บนยอดดอยสามารถชมวิวทิวทัศน์เมืองพานได้รอบทิศ 360 องศา\n\n"
            "🎨 ข้อมูลอ้างอิงสำหรับศิลปิน:\n"
            "• จุดเด่นทางสายตา: องค์พระธาตุและบันไดนาคบนยอดดอยสูง พร้อมทิวทัศน์ทะเลหมอกยามเช้าและทุ่งนาเบื้องล่าง\n"
            "• โทนสีและแสง: แสงยามรุ่งอรุณ (สมชื่อ 'จอมแจ้ง') สีทองของพระธาตุตัดกับม่านหมอกสีขาวอมฟ้า"
        ),
        "description_en": (
            "Wat Phra That Chom Chaeng sits atop Doi Pa Sang in Muang Kham Subdistrict, the highest temple in Phan District (~1,350 ft). "
            "Restored by revered monk Kruba Srivichai in 1929, it offers panoramic 360-degree views of the surrounding valley.\n\n"
            "🎨 Artist Reference Notes:\n"
            "• Visual Focus: Hilltop pagoda and staircase overlooking morning mist and distant plains.\n"
            "• Palette & Light: Dawn light ('Chom Chaeng') illuminating golden spires above cool misty blue valleys."
        ),
        "address_th": "บ้านร่องบอน หมู่ 12 ตำบลม่วงคำ อำเภอพาน จังหวัดเชียงราย 57120",
        "address_en": "Ban Rong Bon, Moo 12, Muang Kham Subdistrict, Phan District, Chiang Rai 57120",
        "hours_th": "เปิดทุกวัน 06:00 – 18:00 น.",
        "hours_en": "Daily 06:00 AM – 06:00 PM",
        "fee_th": "เข้าชมฟรี",
        "fee_en": "Free admission",
        "latitude": 19.4950,
        "longitude": 99.7420,
        "images": [],
    },
    {
        "slug": "wat-phra-that-chom-rung",
        "name_th": "วัดพระธาตุจอมรุ่ง",
        "name_en": "Wat Phra That Chom Rung",
        "category_th": "วัดและโบราณสถาน",
        "category_en": "Temple & Heritage",
        "summary_th": "พระธาตุเก่าแก่ในตำบลแม่เย็น สร้างราว พ.ศ. 1837 บรรจุพระเกศาธาตุ และได้รับการบูรณะโดยครูบาเจ้าศรีวิชัย",
        "summary_en": "An ancient pagoda in Mae Yen Subdistrict founded around 1294 CE and restored by Kruba Srivichai in 1931.",
        "description_th": (
            "วัดพระธาตุจอมรุ่งตั้งอยู่ที่ตำบลแม่เย็น อำเภอพาน ตามตำนานระบุว่าสร้างขึ้นราวปี พ.ศ. 1837 โดยเจ้าเมืองภูกามยาว "
            "เพื่อบรรจุเส้นพระเกศาของพระพุทธเจ้า ต่อมาได้รับการบูรณะโดยครูบาเจ้าศรีวิชัยในปี พ.ศ. 2474 นับเป็นอีกหนึ่งพระธาตุคู่บ้านคู่เมืองของอำเภอพาน\n\n"
            "🎨 ข้อมูลอ้างอิงสำหรับศิลปิน:\n"
            "• จุดเด่นทางสายตา: องค์พระธาตุเจดีย์ทรงล้านนาโบราณท่ามกลางบรรยากาศเงียบสงบของชุมชนชนบทและทิวเขา\n"
            "• โทนสีและแสง: แสงเช้าอันอบอุ่น (สมชื่อ 'จอมรุ่ง') ให้โทนสีทอง-ส้มอ่อนตัดกับสีเขียวของต้นไม้"
        ),
        "description_en": (
            "Located in Mae Yen Subdistrict, Wat Phra That Chom Rung is a historic Lanna pagoda traditionally dated to 1294 CE "
            "and later restored by Kruba Srivichai in 1931.\n\n"
            "🎨 Artist Reference Notes:\n"
            "• Visual Focus: Classic Lanna pagoda silhouette framed by quiet rural greenery and hills.\n"
            "• Palette & Light: Early morning sunrise glow ('Chom Rung') with soft amber and gold highlights."
        ),
        "address_th": "ตำบลแม่เย็น อำเภอพาน จังหวัดเชียงราย 57280",
        "address_en": "Mae Yen Subdistrict, Phan District, Chiang Rai 57280",
        "hours_th": "เปิดทุกวัน 06:00 – 18:00 น.",
        "hours_en": "Daily 06:00 AM – 06:00 PM",
        "fee_th": "เข้าชมฟรี",
        "fee_en": "Free admission",
        "latitude": 19.42653,
        "longitude": 99.73221,
        "images": [
            {
                "image_url": "/static/samples/chom-rung.svg",
                "caption_th": "องค์พระธาตุจอมรุ่งยามรุ่งอรุณ",
                "caption_en": "Phra That Chom Rung at dawn",
            }
        ],
    },
    {
        "slug": "wat-phra-that-sam-duang",
        "name_th": "วัดพระธาตุสามดวง (พระเจดีย์สามองค์)",
        "name_en": "Wat Phra That Sam Duang (Three Pagodas)",
        "category_th": "วัดและโบราณสถาน",
        "category_en": "Temple & Heritage",
        "summary_th": "โบราณสถานอายุกว่า 700 ปีในตำบลป่าหุ่ง โดดเด่นด้วยองค์พระเจดีย์เก่าแก่ 3 องค์ตั้งลดหลั่นบนเนินเขา",
        "summary_en": "A 700-year-old heritage site in Pa Hung Subdistrict featuring three ancient pagodas arranged along a gentle hillside.",
        "description_th": (
            "วัดพระธาตุสามดวงตั้งอยู่ที่ตำบลป่าหุ่ง อำเภอพาน เดิมเป็นวัดร้างโบราณอายุไม่ต่ำกว่า 700 ปี "
            "จุดเด่นคือมีองค์พระธาตุ (พระเจดีย์) เก่าแก่ 3 องค์ตั้งลดหลั่นกันบนเนินสูง ห่างกันองค์ละประมาณ 100–200 เมตร "
            "เชื่อว่าบรรจุอัฐิธาตุของพระอรหันต์ และมีประเพณีสรงน้ำพระธาตุเดือน 9 เป็งเป็นประจำทุกปี\n\n"
            "🎨 ข้อมูลอ้างอิงสำหรับศิลปิน:\n"
            "• จุดเด่นทางสายตา: องค์เจดีย์โบราณ 3 องค์เรียงตัวลดหลั่นเป็นจังหวะ (Rhythm & Perspective) บนเนินป่าเขียวขจี\n"
            "• โทนสีและพื้นผิว: พื้นผิวอิฐเก่าและปูนโบราณสีน้ำตาลอมส้ม-เทา ตัดกับต้นไม้ใหญ่รอบเนินเขา"
        ),
        "description_en": (
            "Wat Phra That Sam Duang in Pa Hung Subdistrict is a 700-year-old ancient temple site distinguished by three historic "
            "pagodas stepped along a forested ridge.\n\n"
            "🎨 Artist Reference Notes:\n"
            "• Visual Focus: Three ancient pagodas creating natural depth and visual rhythm across the hillside.\n"
            "• Palette & Texture: Weathered brick and aged stucco tones set against lush woodland greens."
        ),
        "address_th": "บ้านป่าหุ่ง หมู่ 1 / ศาลาวังโค้ง หมู่ 14 ตำบลป่าหุ่ง อำเภอพาน จังหวัดเชียงราย 57120",
        "address_en": "Pa Hung Subdistrict, Phan District, Chiang Rai 57120",
        "hours_th": "เปิดทุกวัน 06:00 – 18:00 น.",
        "hours_en": "Daily 06:00 AM – 06:00 PM",
        "fee_th": "เข้าชมฟรี",
        "fee_en": "Free admission",
        "latitude": 19.569367,
        "longitude": 99.696333,
        "images": [
            {
                "image_url": "/static/samples/sam-duang.svg",
                "caption_th": "องค์พระธาตุทั้ง 3 องค์บนเนินเขา",
                "caption_en": "Three ancient pagodas on the hillside",
            }
        ],
    },
    {
        "slug": "doi-hua-ngom-rice-fields",
        "name_th": "วิวทุ่งนา ดอยหัวง้ม",
        "name_en": "Doi Hua Ngom Rice Fields",
        "category_th": "ธรรมชาติและวิถีชีวิต",
        "category_en": "Nature & Countryside",
        "summary_th": "ทัศนียภาพทุ่งนาผืนใหญ่โอบล้อมเชิงดอยหัวง้ม (ดอยด้วน) โซนตำบลเวียงห้าว อำเภอพาน เปลี่ยนสีสวยงามตามฤดูกาล",
        "summary_en": "Expansive rice paddies stretching beneath the distinctive Doi Hua Ngom ridge in Wiang Hao, Phan District, shifting from emerald green to harvest gold.",
        "description_th": (
            "ดอยหัวง้ม (หรือดอยด้วน) เป็นแนวเขาเอกลักษณ์ทางทิศตะวันออกของอำเภอพาน โซนตำบลเวียงห้าว "
            "บริเวณที่ราบเชิงดอยโอบล้อมด้วยทุ่งนาผืนใหญ่ของเกษตรกรในพื้นที่ ในช่วงฤดูฝน (ก.ค.–ต.ค.) ทุ่งนาจะเขียวขจีตัดกับสายหมอกยามเช้า "
            "และในช่วงปลายฝนต้นหนาว (พ.ย.) จะเปลี่ยนเป็นสีเหลืองทองอร่าม งดงามด้วยวิถีชีวิตชนบทล้านนาอันเงียบสงบ\n\n"
            "🎨 ข้อมูลอ้างอิงสำหรับศิลปิน:\n"
            "• จุดเด่นทางสายตา: เส้นขอบฟ้าของยอดดอยหัวง้มที่ทอดยาวตัดกับผืนนาสี่เหลี่ยมและกระท่อมกลางทุ่ง\n"
            "• โทนสีตามฤดูกาล: ฤดูฝนใช้โทนสีเขียวสด-เขียวมรกต (Emerald/Lime) ตัดฟ้าใส ส่วนฤดูเก็บเกี่ยวใช้โทนสีเหลืองทอง-น้ำตาลอบอุ่น"
        ),
        "description_en": (
            "Doi Hua Ngom (also known locally as Doi Duan) rises east of Phan town near Wiang Hao Subdistrict, "
            "framed by sweeping community rice paddies. From July to October the fields glow vibrant green beneath morning mist, "
            "turning golden yellow by November during harvest season.\n\n"
            "🎨 Artist Reference Notes:\n"
            "• Visual Focus: Distinctive flat-crested mountain silhouette rising behind geometric rice paddies and wooden field huts.\n"
            "• Seasonal Palette: Lush emerald and lime greens in rainy season; warm golden ochre and amber during harvest."
        ),
        "address_th": "โซนตำบลเวียงห้าว อำเภอพาน จังหวัดเชียงราย 57120",
        "address_en": "Wiang Hao Subdistrict area, Phan District, Chiang Rai 57120",
        "hours_th": "เปิดชมได้ตลอดวัน (แสงสวยสุดช่วง 06:30–08:30 น. และ 16:30–18:00 น.)",
        "hours_en": "Open all day (best light 06:30–08:30 AM & 04:30–06:00 PM)",
        "fee_th": "เข้าชมฟรี",
        "fee_en": "Free admission",
        "latitude": 19.5263,
        "longitude": 99.8541,
        "images": [
            {
                "image_url": "/static/samples/doi-hua-ngom.svg",
                "caption_th": "วิวทุ่งนาและแนวเขาดอยหัวง้ม",
                "caption_en": "Rice paddies with Doi Hua Ngom mountain backdrop",
            }
        ],
    },
    {
        "slug": "tham-pha-yao",
        "name_th": "ถ้ำผายาว (บ้านดงเจริญ)",
        "name_en": "Tham Pha Yao Cave (Ban Dong Charoen)",
        "category_th": "ธรรมชาติและถ้ำ",
        "category_en": "Nature & Cave",
        "summary_th": "ถ้ำธรรมชาติขนาดใหญ่ในเขต ต.ม่วงคำ อ.พาน มีบันไดขึ้น 331 ขั้น โถงถ้ำสูงเท่าตึก 5 ชั้น และ 'ราชินีหินย้อย' สีขาวระยิบระยับ",
        "summary_en": "A grand mountain cave in Muang Kham, Phan District, reached via 331 steps, featuring a 5-story cavern hall and the glittering white 'Queen of Stalactites'.",
        "description_th": (
            "ถ้ำผายาวตั้งอยู่ที่บ้านดงเจริญ หมู่ 13 ตำบลม่วงคำ อำเภอพาน ในเขตอุทยานแห่งชาติดอยหลวง "
            "การเดินทางเข้าชมต้องเดินขึ้นบันได 331 ขั้นท่ามกลางป่าไม้ร่มรื่น เมื่อเข้าสู่ภายในจะพบโถงถ้ำขนาดใหญ่คล้ายท้องพระโรง "
            "(สูงเทียบเท่าตึก 5 ชั้น) พร้อมหินงอกหินย้อยรูปร่างแปลกตา เช่น ช้าง ม้า พญานาค และไฮไลต์สำคัญ 'ราชินีหินย้อย' "
            "หินย้อยเนื้อสีขาวขนาดใหญ่ที่มีผลึกแร่ระยิบระยับคล้ายเพชรเมื่อกระทบแสงไฟ\n\n"
            "🎨 ข้อมูลอ้างอิงสำหรับศิลปิน:\n"
            "• จุดเด่นทางสายตา: ราชินีหินย้อยสีขาวนวลท่ามกลางโถงถ้ำมืดสนิท และลำแสงไฟฉายที่สาดกระทบผลึกหิน\n"
            "• โทนสีและแสง: แสงตัดกันสูง (High Contrast) โทนสีดำ-เทาเข้มของผนังถ้ำขับให้หินย้อยสีขาวอมครีมดูเรืองแสงโดดเด่น"
        ),
        "description_en": (
            "Tham Pha Yao Cave lies in Ban Dong Charoen, Muang Kham Subdistrict, Phan District, within Doi Luang National Park. "
            "Visitors climb 331 shaded forest steps to enter a vast 5-story-high cavern hall adorned with natural formations "
            "and its centerpiece, the 'Queen of Stalactites'—a massive white formation sparkling with mineral crystals.\n\n"
            "🎨 Artist Reference Notes:\n"
            "• Visual Focus: The luminous white Queen of Stalactites emerging from deep cavern darkness under dramatic beam light.\n"
            "• Palette & Light: High-contrast chiaroscuro—deep charcoal cavern walls framing creamy white crystalline textures."
        ),
        "address_th": "บ้านดงเจริญ หมู่ 13 ตำบลม่วงคำ อำเภอพาน จังหวัดเชียงราย 57120",
        "address_en": "Ban Dong Charoen, Moo 13, Muang Kham Subdistrict, Phan District, Chiang Rai 57120",
        "hours_th": "เปิดทุกวัน 08:00 – 16:30 น. (แนะนำเตรียมไฟฉายและรองเท้าเดินป่า)",
        "hours_en": "Daily 08:00 AM – 04:30 PM (flashlight & sturdy shoes recommended)",
        "fee_th": "เข้าชมฟรี",
        "fee_en": "Free admission",
        "latitude": 19.4803135,
        "longitude": 99.6910491,
        "images": [
            {
                "image_url": "/static/samples/pha-yao.svg",
                "caption_th": "ถ้ำผายาวและราชินีหินย้อย ต.ม่วงคำ",
                "caption_en": "Tham Pha Yao Cave and the Queen of Stalactites",
            }
        ],
    },
]


def ensure_dirs():
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(UPLOADS_DIR, exist_ok=True)


def get_connection():
    ensure_dirs()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def sanitize_slug(raw_slug: str, fallback_text: str = "") -> str:
    candidate = (raw_slug or "").strip().lower()
    if not candidate and fallback_text:
        candidate = fallback_text.strip().lower()
    candidate = re.sub(r"[^a-z0-9\-]+", "-", candidate)
    candidate = re.sub(r"-{2,}", "-", candidate).strip("-")
    if not candidate:
        candidate = f"place-{int(datetime.now().timestamp())}"
    return candidate


def _build_place_fields(payload: dict, existing: dict = None) -> dict:
    existing = existing or {}
    return {
        "name_th": payload.get("name_th", existing.get("name_th", "")).strip(),
        "name_en": payload.get("name_en", existing.get("name_en", "")).strip(),
        "category_th": payload.get("category_th", existing.get("category_th", "แหล่งท่องเที่ยว")).strip() or "แหล่งท่องเที่ยว",
        "category_en": payload.get("category_en", existing.get("category_en", "Attraction")).strip() or "Attraction",
        "summary_th": payload.get("summary_th", existing.get("summary_th", "")).strip(),
        "summary_en": payload.get("summary_en", existing.get("summary_en", "")).strip(),
        "description_th": payload.get("description_th", existing.get("description_th", "")).strip(),
        "description_en": payload.get("description_en", existing.get("description_en", "")).strip(),
        "address_th": payload.get("address_th", existing.get("address_th", "")).strip(),
        "address_en": payload.get("address_en", existing.get("address_en", "")).strip(),
        "hours_th": payload.get("hours_th", existing.get("hours_th", "")).strip(),
        "hours_en": payload.get("hours_en", existing.get("hours_en", "")).strip(),
        "fee_th": payload.get("fee_th", existing.get("fee_th", "")).strip(),
        "fee_en": payload.get("fee_en", existing.get("fee_en", "")).strip(),
        "latitude": float(payload.get("latitude", existing.get("latitude", 19.4422))),
        "longitude": float(payload.get("longitude", existing.get("longitude", 99.6964))),
    }


def init_db():
    if supabase_client.is_enabled():
        _seed_supabase_if_empty()
        return

    conn = get_connection()
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS places (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                slug TEXT UNIQUE NOT NULL,
                name_th TEXT NOT NULL,
                name_en TEXT NOT NULL,
                category_th TEXT NOT NULL DEFAULT 'แหล่งท่องเที่ยว',
                category_en TEXT NOT NULL DEFAULT 'Attraction',
                summary_th TEXT NOT NULL DEFAULT '',
                summary_en TEXT NOT NULL DEFAULT '',
                description_th TEXT NOT NULL DEFAULT '',
                description_en TEXT NOT NULL DEFAULT '',
                address_th TEXT NOT NULL DEFAULT '',
                address_en TEXT NOT NULL DEFAULT '',
                hours_th TEXT NOT NULL DEFAULT '',
                hours_en TEXT NOT NULL DEFAULT '',
                fee_th TEXT NOT NULL DEFAULT '',
                fee_en TEXT NOT NULL DEFAULT '',
                latitude REAL NOT NULL DEFAULT 19.4422,
                longitude REAL NOT NULL DEFAULT 99.6964,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS place_images (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                place_id INTEGER NOT NULL,
                image_url TEXT NOT NULL,
                caption_th TEXT NOT NULL DEFAULT '',
                caption_en TEXT NOT NULL DEFAULT '',
                sort_order INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                FOREIGN KEY (place_id) REFERENCES places(id) ON DELETE CASCADE
            );
            """
        )
        conn.commit()
        _seed_sqlite_if_empty(conn)
    finally:
        conn.close()


def _seed_sqlite_if_empty(conn):
    existing = conn.execute("SELECT COUNT(*) AS cnt FROM places").fetchone()["cnt"]
    if existing > 0:
        return
    now = datetime.now(timezone.utc).isoformat()
    for item in SAMPLE_PLACES:
        cur = conn.execute(
            """
            INSERT INTO places (
                slug, name_th, name_en, category_th, category_en,
                summary_th, summary_en, description_th, description_en,
                address_th, address_en, hours_th, hours_en, fee_th, fee_en,
                latitude, longitude, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                item["slug"], item["name_th"], item["name_en"], item["category_th"], item["category_en"],
                item["summary_th"], item["summary_en"], item["description_th"], item["description_en"],
                item["address_th"], item["address_en"], item["hours_th"], item["hours_en"], item["fee_th"], item["fee_en"],
                item["latitude"], item["longitude"], now, now,
            ),
        )
        place_id = cur.lastrowid
        for idx, img in enumerate(item["images"]):
            conn.execute(
                """
                INSERT INTO place_images (place_id, image_url, caption_th, caption_en, sort_order, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (place_id, img["image_url"], img["caption_th"], img["caption_en"], idx, now),
            )
    conn.commit()


def _seed_supabase_if_empty():
    try:
        rows = supabase_client.rest_get("places", "select=id&limit=1")
        if rows:
            return
        now = datetime.now(timezone.utc).isoformat()
        for item in SAMPLE_PLACES:
            fields = {k: v for k, v in item.items() if k != "images"}
            fields["created_at"] = now
            fields["updated_at"] = now
            created = supabase_client.rest_insert("places", fields)
            for idx, img in enumerate(item["images"]):
                supabase_client.rest_insert(
                    "place_images",
                    {
                        "place_id": created["id"],
                        "image_url": img["image_url"],
                        "caption_th": img["caption_th"],
                        "caption_en": img["caption_en"],
                        "sort_order": idx,
                        "created_at": now,
                    },
                )
    except Exception as e:
        print(f"[WARN] Supabase seed skipped: {e}")


def list_places(search: str = ""):
    if supabase_client.is_enabled():
        places = supabase_client.rest_get("places", "select=*&order=id.desc")
        if search:
            q = search.strip().lower()
            places = [
                p for p in places
                if any(
                    q in str(p.get(k, "")).lower()
                    for k in ("name_th", "name_en", "category_th", "category_en", "summary_th", "summary_en")
                )
            ]
        all_imgs = supabase_client.rest_get("place_images", "select=*&order=sort_order.asc,id.asc")
        imgs_by_place = {}
        for img in all_imgs:
            imgs_by_place.setdefault(img["place_id"], []).append(img)
        for p in places:
            p["images"] = imgs_by_place.get(p["id"], [])
        return places

    conn = get_connection()
    try:
        if search:
            q = f"%{search.strip()}%"
            rows = conn.execute(
                """
                SELECT * FROM places
                WHERE name_th LIKE ? OR name_en LIKE ? OR category_th LIKE ? OR category_en LIKE ?
                   OR summary_th LIKE ? OR summary_en LIKE ?
                ORDER BY id DESC
                """,
                (q, q, q, q, q, q),
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM places ORDER BY id DESC").fetchall()

        result = []
        for row in rows:
            imgs = conn.execute(
                "SELECT * FROM place_images WHERE place_id = ? ORDER BY sort_order ASC, id ASC",
                (row["id"],),
            ).fetchall()
            data = dict(row)
            data["images"] = [dict(img) for img in imgs]
            result.append(data)
        return result
    finally:
        conn.close()


def get_place_by_slug(slug: str):
    if supabase_client.is_enabled():
        encoded = urllib.parse.quote(slug, safe="")
        rows = supabase_client.rest_get("places", f"select=*&slug=eq.{encoded}&limit=1")
        if not rows:
            return None
        place = rows[0]
        place["images"] = supabase_client.rest_get(
            "place_images", f"select=*&place_id=eq.{place['id']}&order=sort_order.asc,id.asc"
        )
        return place

    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM places WHERE slug = ?", (slug,)).fetchone()
        if not row:
            return None
        imgs = conn.execute(
            "SELECT * FROM place_images WHERE place_id = ? ORDER BY sort_order ASC, id ASC",
            (row["id"],),
        ).fetchall()
        data = dict(row)
        data["images"] = [dict(img) for img in imgs]
        return data
    finally:
        conn.close()


def get_place_by_id(place_id: int):
    if supabase_client.is_enabled():
        rows = supabase_client.rest_get("places", f"select=*&id=eq.{int(place_id)}&limit=1")
        if not rows:
            return None
        place = rows[0]
        place["images"] = supabase_client.rest_get(
            "place_images", f"select=*&place_id=eq.{place['id']}&order=sort_order.asc,id.asc"
        )
        return place

    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM places WHERE id = ?", (place_id,)).fetchone()
        if not row:
            return None
        imgs = conn.execute(
            "SELECT * FROM place_images WHERE place_id = ? ORDER BY sort_order ASC, id ASC",
            (row["id"],),
        ).fetchall()
        data = dict(row)
        data["images"] = [dict(img) for img in imgs]
        return data
    finally:
        conn.close()


def create_place(payload: dict):
    now = datetime.now(timezone.utc).isoformat()
    base_slug = sanitize_slug(payload.get("slug", ""), payload.get("name_en", ""))

    if supabase_client.is_enabled():
        slug = base_slug
        counter = 2
        while supabase_client.rest_get("places", f"select=id&slug=eq.{urllib.parse.quote(slug, safe='')}&limit=1"):
            slug = f"{base_slug}-{counter}"
            counter += 1
        fields = _build_place_fields(payload)
        fields.update({"slug": slug, "created_at": now, "updated_at": now})
        created = supabase_client.rest_insert("places", fields)
        created["images"] = []
        return created

    conn = get_connection()
    try:
        slug = base_slug
        counter = 2
        while conn.execute("SELECT 1 FROM places WHERE slug = ?", (slug,)).fetchone():
            slug = f"{base_slug}-{counter}"
            counter += 1
        f = _build_place_fields(payload)
        cur = conn.execute(
            """
            INSERT INTO places (
                slug, name_th, name_en, category_th, category_en,
                summary_th, summary_en, description_th, description_en,
                address_th, address_en, hours_th, hours_en, fee_th, fee_en,
                latitude, longitude, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                slug, f["name_th"], f["name_en"], f["category_th"], f["category_en"],
                f["summary_th"], f["summary_en"], f["description_th"], f["description_en"],
                f["address_th"], f["address_en"], f["hours_th"], f["hours_en"], f["fee_th"], f["fee_en"],
                f["latitude"], f["longitude"], now, now,
            ),
        )
        conn.commit()
        place_id = cur.lastrowid
    finally:
        conn.close()
    return get_place_by_id(place_id)


def update_place(place_id: int, payload: dict):
    now = datetime.now(timezone.utc).isoformat()

    if supabase_client.is_enabled():
        existing = get_place_by_id(place_id)
        if not existing:
            return None
        requested_slug = payload.get("slug")
        if requested_slug is not None and requested_slug.strip():
            new_slug = sanitize_slug(requested_slug, payload.get("name_en", existing["name_en"]))
            if new_slug != existing["slug"]:
                conflict = supabase_client.rest_get(
                    "places",
                    f"select=id&slug=eq.{urllib.parse.quote(new_slug, safe='')}&id=neq.{int(place_id)}&limit=1",
                )
                if conflict:
                    new_slug = f"{new_slug}-{place_id}"
        else:
            new_slug = existing["slug"]

        fields = _build_place_fields(payload, existing)
        fields.update({"slug": new_slug, "updated_at": now})
        updated = supabase_client.rest_update("places", f"id=eq.{int(place_id)}", fields)
        if not updated:
            return None
        updated["images"] = existing.get("images", [])
        return updated

    conn = get_connection()
    try:
        existing_row = conn.execute("SELECT * FROM places WHERE id = ?", (place_id,)).fetchone()
        if not existing_row:
            return None
        existing = dict(existing_row)
        requested_slug = payload.get("slug")
        if requested_slug is not None and requested_slug.strip():
            new_slug = sanitize_slug(requested_slug, payload.get("name_en", existing["name_en"]))
            if new_slug != existing["slug"]:
                conflict = conn.execute(
                    "SELECT 1 FROM places WHERE slug = ? AND id != ?",
                    (new_slug, place_id),
                ).fetchone()
                if conflict:
                    new_slug = f"{new_slug}-{place_id}"
        else:
            new_slug = existing["slug"]

        f = _build_place_fields(payload, existing)
        conn.execute(
            """
            UPDATE places SET
                slug = ?, name_th = ?, name_en = ?, category_th = ?, category_en = ?,
                summary_th = ?, summary_en = ?, description_th = ?, description_en = ?,
                address_th = ?, address_en = ?, hours_th = ?, hours_en = ?, fee_th = ?, fee_en = ?,
                latitude = ?, longitude = ?, updated_at = ?
            WHERE id = ?
            """,
            (
                new_slug, f["name_th"], f["name_en"], f["category_th"], f["category_en"],
                f["summary_th"], f["summary_en"], f["description_th"], f["description_en"],
                f["address_th"], f["address_en"], f["hours_th"], f["hours_en"], f["fee_th"], f["fee_en"],
                f["latitude"], f["longitude"], now, place_id,
            ),
        )
        conn.commit()
    finally:
        conn.close()
    return get_place_by_id(place_id)


def delete_place(place_id: int) -> bool:
    if supabase_client.is_enabled():
        existing = get_place_by_id(place_id)
        if not existing:
            return False
        for img in existing.get("images", []):
            supabase_client.storage_delete_by_public_url(img["image_url"])
        deleted = supabase_client.rest_delete("places", f"id=eq.{int(place_id)}")
        return len(deleted) > 0

    conn = get_connection()
    try:
        imgs = conn.execute("SELECT image_url FROM place_images WHERE place_id = ?", (place_id,)).fetchall()
        cur = conn.execute("DELETE FROM places WHERE id = ?", (place_id,))
        conn.commit()
        deleted = cur.rowcount > 0
    finally:
        conn.close()

    if deleted:
        for img in imgs:
            url = img["image_url"]
            if url.startswith("/uploads/"):
                fpath = os.path.join(UPLOADS_DIR, os.path.basename(url))
                if os.path.isfile(fpath):
                    try:
                        os.remove(fpath)
                    except OSError:
                        pass
    return deleted


def add_place_image(place_id: int, image_url: str, caption_th: str = "", caption_en: str = ""):
    now = datetime.now(timezone.utc).isoformat()

    if supabase_client.is_enabled():
        existing_imgs = supabase_client.rest_get(
            "place_images", f"select=sort_order&place_id=eq.{int(place_id)}&order=sort_order.desc&limit=1"
        )
        next_order = (existing_imgs[0]["sort_order"] + 1) if existing_imgs else 0
        return supabase_client.rest_insert(
            "place_images",
            {
                "place_id": int(place_id),
                "image_url": image_url,
                "caption_th": caption_th.strip(),
                "caption_en": caption_en.strip(),
                "sort_order": next_order,
                "created_at": now,
            },
        )

    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT COALESCE(MAX(sort_order), -1) + 1 AS next_order FROM place_images WHERE place_id = ?",
            (place_id,),
        ).fetchone()
        next_order = row["next_order"] if row else 0
        cur = conn.execute(
            """
            INSERT INTO place_images (place_id, image_url, caption_th, caption_en, sort_order, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (place_id, image_url, caption_th.strip(), caption_en.strip(), next_order, now),
        )
        conn.commit()
        img_id = cur.lastrowid
        img = conn.execute("SELECT * FROM place_images WHERE id = ?", (img_id,)).fetchone()
        return dict(img) if img else None
    finally:
        conn.close()


def delete_place_image(image_id: int) -> bool:
    if supabase_client.is_enabled():
        rows = supabase_client.rest_get("place_images", f"select=*&id=eq.{int(image_id)}&limit=1")
        if not rows:
            return False
        supabase_client.storage_delete_by_public_url(rows[0]["image_url"])
        deleted = supabase_client.rest_delete("place_images", f"id=eq.{int(image_id)}")
        return len(deleted) > 0

    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM place_images WHERE id = ?", (image_id,)).fetchone()
        if not row:
            return False
        conn.execute("DELETE FROM place_images WHERE id = ?", (image_id,))
        conn.commit()
        image_url = row["image_url"]
    finally:
        conn.close()

    if image_url.startswith("/uploads/"):
        fpath = os.path.join(UPLOADS_DIR, os.path.basename(image_url))
        if os.path.isfile(fpath):
            try:
                os.remove(fpath)
            except OSError:
                pass
    return True
