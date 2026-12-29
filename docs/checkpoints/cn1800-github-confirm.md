# CN1800 — Claude xác nhận file thật trên GitHub

- 2026-12-29: batch 001–008, 200 ID, 400 file tại `assets/cn-expansion/`. SHA-256 từng file khớp 400/400, WebP mở được 1280x720.
- Lưu ý batch 005: mã zip thực 59caef58… khác mã 459c6283… ghi trong SHA256SUMS.txt (vỏ zip), nhưng 50/50 file bên trong khớp mã từng file. 7 zip còn lại khớp.
- 2026-12-29 (lượt 2): batch 009–010 và 012–028, 475 ID, 770 file. SHA-256 từng file khớp 770/770, WebP mở được 1280x720. Dải ID: CN-CH-231..280 (batch 009–010), CN-CO-046..290 (batch 012–021), CN-EN-031..210 (batch 021–028).
- 2026-12-29: thay CN-CH-056 bằng bản làm lại (`cn1800-redo-CN-CH-056.zip`), 2 file, SHA-256 khớp.
- GIỮ LẠI batch 011 (CN-CH-281..290, CN-CO-031..045, 25 ID): file CN-CH-283.webp rỗng 0 byte, chưa đẩy file nào của batch này.
- 2026-12-29 (lượt 3): batch 029–068, 1.000 ID, 1.340 file. SHA-256 từng file khớp 1.340/1.340, vỏ 40 zip khớp, WebP mở được 1280x720. Dải ID: CN-EN-211..290 (batch 029–032), CN-PR-041..380 (batch 032–045), CN-MO-041..380 (batch 045–059), CN-FX-021..180 (batch 059–065), CN-CL-001..080 (batch 065–068).
- 2026-12-29 (lượt 4): batch 069–072, 100 ID, 100 file. SHA-256 từng file khớp 100/100, vỏ 4 zip khớp, OGG mở được bằng ffprobe (Vorbis 44,1 kHz mono, 12 giây). Dải ID: CN-AU-011..110.
- 2026-12-29 (lượt 4): kiểm lại batch 011, CN-CH-283.webp trên Drive vẫn rỗng 0 byte, tiếp tục giữ lại cả batch.
- 2026-12-29 (lượt 5): batch 011 bản làm lại (`cn1800-batch-011-v2-part1.zip` + `part2.zip`), 25 ID, 50 file. SHA-256 từng file khớp 50/50, vỏ 2 zip khớp, WebP mở được 1280x720. Dải ID: CN-CH-281..290, CN-CO-031..045. Hết giữ lại batch 011.
- 2026-12-29 (lượt 5): GIỮ LẠI batch 073 (13 bản sửa âm thanh CN-AU-011, 027, 037, 055, 057, 059, 069, 071, 078, 085, 097, 104, 106). File khớp SHA-256 13/13, OGG mở được, nhưng trùng tên file đã có và nội dung khác: giữ bản cũ, chờ chủ repo duyệt ghi đè.
- Lưu ý batch 021: mã vỏ zip lệch với SHA256SUMS.txt, nhưng 45/45 file bên trong khớp mã từng file.
- Điểm QA nội dung là của Muse, Claude chưa chấm lại. Chuyển động vẫn MOTION-HOLD/KEYFRAME-READY.
- Muse: đổi các ID dưới đây từ CHỜ FILE sang đã có file trong manifest. Zip Drive chưa xóa.

ID: CN-CH-031, CN-CH-032, CN-CH-033, CN-CH-034, CN-CH-035, CN-CH-036, CN-CH-037, CN-CH-038, CN-CH-039, CN-CH-040, CN-CH-041, CN-CH-042, CN-CH-043, CN-CH-044, CN-CH-045, CN-CH-046, CN-CH-047, CN-CH-048, CN-CH-049, CN-CH-050, CN-CH-051, CN-CH-052, CN-CH-053, CN-CH-054, CN-CH-055, CN-CH-056, CN-CH-057, CN-CH-058, CN-CH-059, CN-CH-060, CN-CH-061, CN-CH-062, CN-CH-063, CN-CH-064, CN-CH-065, CN-CH-066, CN-CH-067, CN-CH-068, CN-CH-069, CN-CH-070, CN-CH-071, CN-CH-072, CN-CH-073, CN-CH-074, CN-CH-075, CN-CH-076, CN-CH-077, CN-CH-078, CN-CH-079, CN-CH-080, CN-CH-081, CN-CH-082, CN-CH-083, CN-CH-084, CN-CH-085, CN-CH-086, CN-CH-087, CN-CH-088, CN-CH-089, CN-CH-090, CN-CH-091, CN-CH-092, CN-CH-093, CN-CH-094, CN-CH-095, CN-CH-096, CN-CH-097, CN-CH-098, CN-CH-099, CN-CH-100, CN-CH-101, CN-CH-102, CN-CH-103, CN-CH-104, CN-CH-105, CN-CH-106, CN-CH-107, CN-CH-108, CN-CH-109, CN-CH-110, CN-CH-111, CN-CH-112, CN-CH-113, CN-CH-114, CN-CH-115, CN-CH-116, CN-CH-117, CN-CH-118, CN-CH-119, CN-CH-120, CN-CH-121, CN-CH-122, CN-CH-123, CN-CH-124, CN-CH-125, CN-CH-126, CN-CH-127, CN-CH-128, CN-CH-129, CN-CH-130, CN-CH-131, CN-CH-132, CN-CH-133, CN-CH-134, CN-CH-135, CN-CH-136, CN-CH-137, CN-CH-138, CN-CH-139, CN-CH-140, CN-CH-141, CN-CH-142, CN-CH-143, CN-CH-144, CN-CH-145, CN-CH-146, CN-CH-147, CN-CH-148, CN-CH-149, CN-CH-150, CN-CH-151, CN-CH-152, CN-CH-153, CN-CH-154, CN-CH-155, CN-CH-156, CN-CH-157, CN-CH-158, CN-CH-159, CN-CH-160, CN-CH-161, CN-CH-162, CN-CH-163, CN-CH-164, CN-CH-165, CN-CH-166, CN-CH-167, CN-CH-168, CN-CH-169, CN-CH-170, CN-CH-171, CN-CH-172, CN-CH-173, CN-CH-174, CN-CH-175, CN-CH-176, CN-CH-177, CN-CH-178, CN-CH-179, CN-CH-180, CN-CH-181, CN-CH-182, CN-CH-183, CN-CH-184, CN-CH-185, CN-CH-186, CN-CH-187, CN-CH-188, CN-CH-189, CN-CH-190, CN-CH-191, CN-CH-192, CN-CH-193, CN-CH-194, CN-CH-195, CN-CH-196, CN-CH-197, CN-CH-198, CN-CH-199, CN-CH-200, CN-CH-201, CN-CH-202, CN-CH-203, CN-CH-204, CN-CH-205, CN-CH-206, CN-CH-207, CN-CH-208, CN-CH-209, CN-CH-210, CN-CH-211, CN-CH-212, CN-CH-213, CN-CH-214, CN-CH-215, CN-CH-216, CN-CH-217, CN-CH-218, CN-CH-219, CN-CH-220, CN-CH-221, CN-CH-222, CN-CH-223, CN-CH-224, CN-CH-225, CN-CH-226, CN-CH-227, CN-CH-228, CN-CH-229, CN-CH-230

ID lượt 2: CN-CH-231..280, CN-CO-046..290, CN-EN-031..210 (đủ mọi số trong dải).

ID lượt 3: CN-EN-211..290, CN-PR-041..380, CN-MO-041..380, CN-FX-021..180, CN-CL-001..080 (đủ mọi số trong dải).

ID lượt 4: CN-AU-011..110 (đủ mọi số trong dải).

ID lượt 5: CN-CH-281..290, CN-CO-031..045 (đủ mọi số trong dải).
