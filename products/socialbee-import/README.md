# SocialBee import files (SocialBee's CSV template)

Columns match SocialBee's sample exactly: `text, link, imageUrls, gifUrls, videoUrls, postAtSpecificTime`.
Each file holds one platform's version of the posts for one category. Images are public links hosted
on Gumroad. `postAtSpecificTime` holds a specific date and time for every post (Central time, stored in UTC as
SocialBee requires): Tuesdays tips, Wednesdays free cheat sheets, Thursdays handbook promos, Jan 5 to Jan 28,
2027. See `posting-schedule.md` for every date and time in Central time.

| File | SocialBee category | Profile to select | Posts |
|---|---|---|---|
| `faqs-and-insights-linkedin.csv` | Faqs and insights | LinkedIn | 16 (8 tips, 8 free cheat sheets) |
| `faqs-and-insights-facebook.csv` | Faqs and insights | Facebook page | 16 |
| `faqs-and-insights-instagram.csv` | Faqs and insights | Instagram | 16 |
| `promotional-linkedin.csv` | Promotional | LinkedIn | 8 (4 nonprofit, 4 church handbook) |
| `promotional-facebook.csv` | Promotional | Facebook page | 8 |
| `promotional-instagram.csv` | Promotional | Instagram | 8 |

Order: nonprofit and church posts alternate; the two launch announcements are first in Promotional.

## Steps (repeat for each file)
1. Content → Import CSV.
2. Choose the category and select only the one profile named above.
3. Upload the file and review the preview before confirming.

Upload these files directly. Don't open and re-save them in Excel first: Excel can damage the emoji and
bullets. To read the posts, use `social-posts-month-1.md` in each guide's marketing folder.

Posts that mention LAUNCH20 or CHURCH20: all of Promotional, plus the last cheat sheet post for each
guide (week 4). Set an expiration on those or edit the code line when the launch offer ends.
