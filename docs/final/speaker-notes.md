# Borrowed · Final Presentation · Speaker Notes

## Slide 1 · FINAL PRESENTATION · DECEMBER 3, 2026 — Borrowed

JOMAR · about 0:45 Good morning. We’re Borrowed: Jomar, Rhyon, Sagar and Luis. Here’s the whole idea in one line: wear the look, return the bill. Borrowed rents designer clothing, luxury streetwear and watches for four days, for a fraction of retail. Over the next 30 minutes each of us will walk you through the part we owned. I’ll set up the idea and our strategy, Rhyon will show the website, Sagar the marketing, and Luis the data, including what worked and what didn’t. Then I’ll close with what we’d do next. (The image on the right is a frame from the Reel we published yesterday morning.)

## Slide 2 · THE TEAM — Four people, four jobs.

JOMAR · about 1:15 Each of us owned one part of the business, and that’s how we’ll present. I was project manager: I ran the timeline, our check-ins, and made sure every deliverable went in on time. Rhyon led the website: building and deploying the site you’ll see in a minute. Sagar led marketing: the brand voice, the creative and our Instagram. Luis owned data: the Airtable database behind every reservation, Google Analytics, and the analysis of our results. Everyone reviewed every milestone before it went out. So when you see a slide, you’re hearing from the person who built that part. Let me start with the idea.

## Slide 3 · THE IDEA — $1,250

JOMAR · about 1:30 This is the whole business in two numbers. The Noir Column gown costs one thousand two hundred fifty dollars to buy. With Borrowed, you wear it for four days for seventy-five. That’s ninety-four percent less. And it works the same way across the catalog. A Chrome Hearts hoodie is fourteen hundred dollars retail and sixty to rent. A Rolex GMT-Master is twenty-two thousand to buy and two hundred twenty-five for a weekend. The rental includes cleaning, and every piece is authenticated before it goes out. Our customer doesn’t need to own these pieces. They need them for one night. Which brings me to the problem we’re solving.

## Slide 4 · THE PROBLEM — Big nights happen a few times a year. Designer budgets don’t.

JOMAR · about 1:30 Here’s the problem. People aged eighteen to twenty-five have a handful of big nights every year: a formal, a job interview, a career fair, graduation photos, a concert. For those nights, they want to look like they own something special. But a designer look costs six hundred to over three thousand dollars, and a luxury watch costs more than many people pay in rent for a year. So today they choose between two bad options: overspend on something they’ll wear once, or buy fast fashion that doesn’t look the part. Our customer is style-conscious, on a budget, and on Instagram every day. That told us where to market, and Sagar will cover that. The real question for us was: do enough people want this to justify buying inventory? That’s our strategy.

## Slide 5 · OUR STRATEGY — Prove demand before buying a single piece.

JOMAR · about 1:30 Renting luxury pieces is inventory-heavy. One wrong watch is a twenty-thousand-dollar mistake. So we did what startups do: we tested demand before spending anything on stock. Step one: anyone can reserve a look for free. They choose the piece, their size and their event date. We take no payment. In return they get first access and twenty percent off when we launch in Spring 2027. Step two: every reservation is saved to our database with the look, the size, the occasion and how they found us. That’s real demand data, not a survey. Step three: we buy only what people actually reserved, in the sizes they need. That makes the website the heart of the test. Rhyon, take it away. [Hand off to Rhyon.]

## Slide 6 · PART 2 · RHYON, WEBSITE LEAD — The website

RHYON · about 0:20 Thanks, Jomar. I built the website, which is where every reservation happens. Let me show you what it looks like and how it works.

## Slide 7 · THE LIVE SITE — A boutique, not a form.

RHYON · about 1:45 [Optional: open borrowed-rentals.netlify.app on your phone or the projector.] Our goal was for the site to feel like a boutique, not a sign-up form. People are reserving a fourteen-hundred-dollar hoodie or a twenty-thousand-dollar watch, so the site has to look like it belongs in that world. We went with a quiet-luxury direction: a cream and near-black palette, a serif for headlines, lots of white space, and editorial photography. On every piece, you see the retail price struck through next to our rental price. That comparison is our strongest sales argument, so it’s everywhere. This week we added the section you’re looking at: our Chrome Hearts Reel playing right on the homepage, next to a live chart of what people are reserving for, pulled from our real reservations. So the site now shows social proof from our own data. And it’s built mobile-first, because almost all our audience arrives from Instagram on a phone.

## Slide 8 · THE CATALOG — 116 pieces in three rooms.

RHYON · about 1:30 The plan started with fifteen looks. The catalog grew to one hundred sixteen pieces, because we learned people don’t only want a full outfit, they want the one piece that changes the fit. There are twenty-nine complete looks across four collections: Formal, Interview-Ready, Grad Photos and Streetwear. Sixty-two single pieces: Chrome Hearts jewelry and denim, Amiri, Sp5der, Denim Tears, designer sneakers and tailoring. And twenty-five watches in what we call The Watch Room: Rolex, Audemars Piguet, Patek Philippe and Cartier. Rentals start at thirty-five dollars and go up to nineteen hundred fifty for the rarest watch. Every piece has its own size picker. A suit asks for jacket and trouser sizes separately, a ring asks for a ring size, a watch is one size. That matters for Luis’s data, because we know exactly which sizes to buy.

## Slide 9 · THE RESERVATION FLOW — Under a minute, start to finish.

RHYON · about 1:30 Here’s what happens when someone reserves. One: they pick a look or a single piece. Two: they choose a size for each part. A suit asks for jacket and trousers separately. Three: they tell us the event type and the date. Four is the part you don’t see. The form goes to a small serverless function on Netlify. It checks every field, rejects anything malformed, and has a hidden honeypot field that catches spam bots. Five: the reservation is saved to Airtable and counted as a conversion in Google Analytics. Luis will show you that pipeline in detail. The whole flow takes under a minute, and nobody is asked for a credit card, which keeps the friction close to zero.

## Slide 10 · THE TECH STACK — Six free tools, one system.

RHYON · about 1:30 Here’s how it all fits together, and every tool on this slide was free. Claude, the AI, was our accelerator. It wrote the site code, the copy and the ad designs with us, and now runs our daily Instagram posting. GitHub stores every file and every change, so the whole team can see the history. It also hosts the images for our Instagram posts. Netlify hosts the site and runs the serverless function I just described. Airtable is our database: one table for reservations, one for the email list. Google Analytics tracks visits and conversions. And Windsor.ai connects to Instagram, so posts publish automatically on schedule and we can pull performance data back out. That’s the build. Now Sagar will show you how we got the word out. [Hand off to Sagar.]

## Slide 11 · PART 3 · SAGAR, MARKETING LEAD — Marketing

SAGAR · about 0:20 Thanks, Rhyon. I led marketing. I’ll show you the brand, the content system we built, the drop we published yesterday, and an honest look at how far it reached.

## Slide 12 · THE BRAND — One look, every post.

SAGAR · about 1:30 Our brand is quiet luxury. Every post follows the same formula, so the grid reads like one magazine instead of random ads. First, a short line in serif italic that sounds confident, never salesy: "Wear the grail. Skip the receipt." "One pendant changes the whole fit." "Two time zones. One weekend." Second, the price math, always: our rental price big, the retail price struck through beside it. That comparison does the selling for us. Third, one call to action: link in bio, reserve free. Same dark background, same cream type, same layout every time. Our brand rule is that the product is the hero, and we never shout. The watch post on the right went up yesterday, and I’ll come back to why we chose watches.

## Slide 13 · THE CONTENT ENGINE — We built a system, not a campaign.

SAGAR · about 1:30 Most student projects post a few ads and stop. We wanted something that would keep running without us. So we built a content engine. We planned twenty-one days of posts, one hero piece per day, from November nineteenth to December ninth. Each day has a feed post and a matching story, designed from a template so they all match the brand. All of it lives in one schedule file in our GitHub repository. Every day at twelve fifteen, an automated task reads the schedule, publishes the post and the story through the Windsor.ai connector, and reports back. If a post was already published by hand, it skips it, so nothing is posted twice. By today, that’s twenty-five feed posts in four formats: single posts, stories, a Reel and a carousel, which I’ll show next. The automation means the brand shows up every day, even during exam week. [Note: check the count on the morning of the presentation. Day 15 will have posted on Dec 3 at 12:15 if we present after that.]

## Slide 14 · YESTERDAY’S FINALE DROP — Three posts in one day.

SAGAR · about 1:30 [Optional: play the Reel from our Instagram, it’s 19 seconds.] For the final week we wanted to go bigger, so yesterday we published three posts. First, a Reel: six Chrome Hearts pieces cut to a beat with camera-flash transitions. Each piece shows its rental price against retail, and it ends with the total: twelve thousand two hundred dollars of Chrome Hearts, or four hundred twenty dollars to rent all six. Video gets the most reach on Instagram, which is why we added it. Second, an eight-slide carousel: a full Chrome Hearts outfit, piece by piece. The last slide does the math: seven thousand five hundred to buy, three hundred five to rent. Keep seven thousand one hundred ninety-five dollars, keep the look. Carousels get saved and shared, and that’s the slide people screenshot. Third, a watch post: the Rolex GMT-Master. We chose watches on purpose, because Luis’s data showed watches were our most-reserved category this week. Our marketing followed the data. The Reel also runs on the website homepage now.

## Slide 15 · THE HONEST PART — 1–2

SAGAR · about 1:45 Now the honest part, because this is the most important lesson from my side. Instagram’s own insights show our posts reached one or two accounts each. Across all twenty-one posts before the finale, that’s twenty-three views in total. Why? We launched a brand-new account to zero followers. Instagram shows posts to followers first, then to similar people if they engage. With no followers and no paid boost, the algorithm had nobody to show them to. Our original plan included a paid story ad and outreach through partner accounts, and those are exactly the pieces that put content in front of new people. We focused on making the content great, and under-invested in distribution. But here’s the twist Luis will show you: people still found the site and reserved. Seven of our twelve reservations said they heard about us on Instagram. That points to our personal accounts and friends sharing the link, not the brand account. So the lesson: content is half the job. Distribution is the other half. That’s why our next step is more channels.

## Slide 16 · BEYOND INSTAGRAM — Four more places to be seen.

SAGAR · about 1:30
So distribution is the fix, and Instagram can’t be our only channel. Here are the four we’d add. One, TikTok. It’s where our age group discovers fashion, and it’s already an option on our reserve form. We’d post every Reel there too, add try-on and rent-versus-buy videos, and put a hundred dollars of Spark Ads behind the best one, aimed at eighteen-to-twenty-five-year-olds nearby. Two, Google Search. That catches people at the exact moment they need something, when they type “rent a Rolex” or “designer suit rental near me.” One of our reservations already came from Google with zero ads. Three, YouTube Shorts. Same vertical videos, posted again, no extra production. Four, Pinterest. People plan outfits there weeks ahead, and Luis will show you our customers book seventy-seven days ahead. And every channel gets its own tagged link, so we’ll know which one actually brings reservations. [Hand off to Luis.]

## Slide 17 · PART 4 · LUIS, DATABASE & ANALYTICS — Data & results

LUIS · about 0:20 Thanks, Sagar. I own the data. I’ll show you how it flows, how we did against our goals, what the reservations tell us, and what we learned about measuring.

## Slide 18 · THE DATA PIPELINE — Every reservation, tracked end to end.

LUIS · about 1:30 This is the data pipeline I built. It starts with the source: every link we share carries a UTM tag, a label that tells us where the visitor came from, for example "instagram, social, launch." The visitor fills in the reserve form on the site. Rhyon’s Netlify function validates it and adds a server timestamp. The function then sends it to an Airtable automation through a webhook. The automation checks the type: a reservation goes to the Reservations table, a newsletter sign-up goes to the Email List table. At the same time, Google Analytics logs a conversion event called reserve_look. Every record stores the look, collection, size for each part, event type, event date, how they heard about us, and the UTM source. That gives us real data to decide what to buy. Let’s see the results.

## Slide 19 · RESULTS VS. OUR GOALS — The scorecard.

LUIS · about 1:45 Here’s how we did against the goals in our project plan. Reservations: our goal was thirty, and we got twelve real ones. That’s forty percent of the goal, with almost no reach from the brand account, so every one of those came from people actively sharing the link. Those twelve reservations add up to one thousand two hundred twenty dollars of rental demand, waiting for launch. Instagram reach: the goal was fifteen hundred, and we got twenty-three views. Sagar explained why: we had no audience. Website visits: Google Analytics recorded only seven sessions. But we have twelve reservations, and you can’t reserve without visiting. So GA4 is under-counting, most likely because ad blockers and privacy settings stop the tracking script, which is common with this age group. That also means we can’t calculate an honest conversion rate. We’d rather show you that than a made-up number. The takeaway: Airtable is our source of truth, because it records data on our server, not in the visitor’s browser.

## Slide 20 · WHAT THE RESERVATIONS SAY — People rent for the big night.

LUIS · about 1:30 Now the good news: the reservations tell us a lot. By occasion: formals and galas lead with four, then concerts and nights out with three, interviews with three, and content shoots with two. So people rent for the big night, exactly the problem Jomar described. Content shoots surprised us. Two people reserved pieces specifically to film content. That’s a customer segment we didn’t plan for: creators who need a new look for every video. How they heard about us: seven said Instagram, two said a friend, and one each said Google, a flyer, or other. Remember Sagar’s numbers, though: the brand account barely reached anyone. So "Instagram" here most likely means our personal accounts and stories sharing the link. Word of mouth through people we know was our real channel.

## Slide 21 · THE INSIGHT — Watches are 3 of 12 reservations, and 57% of rental demand.

LUIS · about 1:45 This is my favorite slide, because it changes what we would buy first. The twelve reservations add up to eighty thousand six hundred ninety dollars of retail product that people want to wear. Three of the twelve were watches: a Vacheron Constantin Overseas, a Rolex GMT-Master and a Rolex Datejust. That’s only a quarter of reservations, but seven hundred of our one thousand two hundred twenty dollars in rental demand, fifty-seven percent. Watches carry the business. Second: people book about seventy-seven days ahead on average. Every event date is between January and April. That’s good for us, because we’d have time to buy and authenticate a piece after someone reserves it. Third: a third of people reserved a single piece rather than a full look. That backs up Rhyon’s decision to expand the catalog with single pieces. And this is why Sagar’s watch post went up yesterday: the data told marketing what to push.

## Slide 22 · POPULAR ITEMS — Tailoring and watches lead the list.

LUIS · about 1:15
Now let’s look at what people actually picked. By product line, suits and tailoring lead with four reservations: the After Hours Suit, the Stone Suit, the Onyx Pantsuit and the All-Black Edit. Watches and streetwear are tied at three each, and gowns and dresses have two. Every one of the twelve reservations was a different piece, so no single item is a runaway hit yet. But look at the right side. The most valuable rentals are all watches: the Vacheron Overseas at three twenty-five, the Rolex GMT-Master at two twenty-five, and the Datejust at one fifty. The priciest clothing rental is the Moto Leather jacket at ninety-five. Tailoring brings the volume; watches bring the value.

## Slide 23 · SIZES — Sizes spread wide, so we buy to reservations.

LUIS · about 1:15
Sizes matter because clothing only works if it fits. Here’s what people reserved. For tops, medium came up twice and large once, so medium is our most-requested size. Men’s suit jackets ranged from a 36 short to a 38 regular, with trousers from 28 by 28 to 37 by 34. Women’s sizes ran all the way from 6 to 14. With only twelve reservations, almost every size appeared once, which is exactly why we buy to reservations instead of guessing. And watches are one size fits all, so three of our twelve reservations carry no fit risk at all. That’s another reason watches are a smart first buy.

## Slide 24 · TRENDS — January is the first rush.

LUIS · about 1:15
Two trends stand out. First, timing of the event. Seven of the twelve reservations are for January, three for February, and one each for March and April. So the first rush comes right after the holidays: winter formals, interviews and nights out. That tells us when inventory has to be ready. Second, timing of the reservations. Five came in on November seventeenth, the day we launched on Instagram, and seven came in on December first and second, around our finale drop. Between those two pushes, from November eighteenth to the thirtieth, we got zero. Reservations follow our marketing pushes, so a steady push matters as much as good content.

## Slide 25 · WHAT THE DATA TAUGHT US — Measure at the source.

LUIS · about 1:00 Three lessons on data. One, clean before you count. Our table had fourteen rows, but one was our own setup test and one was blank. Twelve is the honest number. Two, browsers lie. Analytics scripts run in the visitor’s browser and get blocked. Our database records every reservation on the server, so it can’t miss one. Next time we’d send the conversion to Google Analytics from the server too. Three, tag every link. Seven people told us they came from Instagram, but only one arrived with our Instagram tracking tag. The rest came through shared links without a tag, which look like direct traffic. Every link we share, including personal stories, should carry a tag. That’s the data. Jomar will close with what we’d do next. [Hand back to Jomar.]

## Slide 26 · IF WE LAUNCHED TOMORROW — Three moves, straight from the data.

JOMAR · about 1:30 So, what would we do if we launched tomorrow? Three moves, each one from what our teammates just showed you. One, lead with watches. They’re over half of our rental demand, and the three watches people reserved are the first inventory we’d source, along with the top formal looks. We’d buy for real reservations, not guesses. Two, buy the first audience. Sagar showed that great content goes nowhere with zero followers. So we’d run a three-hundred-dollar test: a hundred dollars each behind the Reel on Instagram, as TikTok Spark Ads, and on Google Search, all aimed at eighteen-to-twenty-five-year-olds nearby. Then we’d keep spending on whichever channel brings reservations, and partner with three creators. Luis found that creators rent pieces for content shoots, so they’re both our promoters and our customers. Three, fix the tracking. Tag every link, including personal shares, and record conversions on the server, so our next demand test gives us a conversion rate we can trust.

## Slide 27 · WHAT WE LEARNED AS A TEAM — Four lessons we’ll keep.

JOMAR · about 1:15 As project manager, here’s what I’ll take from this project. First, test before you buy. Twelve free, non-binding reservations told us which pieces, sizes and occasions people want, and it cost us nothing in inventory. Second, distribution is half the job. We built content we’re proud of, but it only matters once people can see it. Next time, audience-building starts on day one, not after the content is ready. Third, trust the source. Our database recorded every reservation. Our analytics script missed most visits. Know which number to believe. Fourth, automate the routine. Our daily posting ran by itself, which freed the four of us to spend our time on analysis and decisions instead of hitting "post." And as a team: splitting ownership clearly, one person per part, is why all four parts were finished and connected on time.

## Slide 28 · THANK YOU — Wear the look. Return the bill.

JOMAR · about 0:30, then questions (about 2 minutes) To sum up: we set out to test whether people want to rent designer looks for their big nights. Twelve people said yes without us spending anything on reach, and the data told us exactly what to buy first and what to fix. The site is live at borrowed-rentals.netlify.app, and you can see everything we posted at borrowed.rentals.co on Instagram. Thank you. We’re happy to take questions. Q&A routing: • Website, catalog, build: Rhyon • Instagram, brand, content: Sagar • Numbers, Airtable, GA4: Luis • Business model, costs, next steps: Jomar Likely questions: • “How would you prevent damage or theft?” Jomar: a card hold equal to a deposit at launch, authentication before and after each rental, and minor damage covered by the rental price. • “Why so few visits?” Luis: GA4 under-counts, Airtable shows 12 real reservations, and we’d fix tracking with server-side events. • “Is it profitable?” Jomar: one $225 watch rental every weekend for a year is over $11,000 on a piece that holds its resale value; we’d model this before buying.
