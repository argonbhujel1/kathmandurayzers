from datetime import datetime, timedelta, date
from models import (
    MuseumItem, ClubLegend, AllTimeXI,
    LeagueStanding,
    db, User, ClubInfo, Match, News, ProductCategory, Product, ProductVariant,
    MembershipPlan, Sponsor, SiteSetting, GalleryImage, Player, Leadership
)
from utils.helpers import slugify
from werkzeug.security import generate_password_hash

def seed_all(app):
    with app.app_context():
        # Admin user
        if not User.query.filter_by(email=app.config['ADMIN_EMAIL']).first():
            admin = User(
                email=app.config['ADMIN_EMAIL'],
                name='Kathmandu Rayzrs FC Admin',
                role='admin'
            )
            admin.set_password(app.config['ADMIN_PASSWORD'])
            db.session.add(admin)

        # Club Info
        club_defaults = [
            ('about_title', 'More Than A Club', 'The Pride of the Capital'),
            ('about_story', 'Our Story', 
             'Kathmandu Rayzrs Football Club is the professional franchise representing the capital city of Nepal. '
             'Formed in 2021 for the inaugural Nepal Super League, the club claimed the first NSL title and continues to compete at the highest level of Nepali franchise football. '
             'Known as The Yoddhas, Rayzrs embody the fighting spirit of Kathmandu — proud, resilient and united. '
             '#RajdhaniKoSaan'),
            ('vision', 'Vision', 'To represent Kathmandu with distinction in national franchise football and inspire the next generation of players and fans across the capital.'),
            ('mission', 'Mission', 'To compete with integrity, develop talent, engage the Yoddha community, and deliver a professional football experience worthy of Nepal\'s capital.'),
            ('values', 'Values', 'Pride • Fight • Unity • Excellence • Capital Spirit'),
            ('established', 'Established', '2021'),
            ('nickname', 'Nickname', 'The Yoddhas'),
            ('stadium', 'Home Stadium', 'Dasharath Rangasala, Kathmandu'),
            ('hashtag', 'Official Hashtag', '#RajdhaniKoSaan'),
            ('competition', 'Competition', 'Nepal Super League (NSL)'),
        ]
        for key, title, content in club_defaults:
            if not ClubInfo.query.filter_by(key=key).first():
                db.session.add(ClubInfo(key=key, title=title, content=content))

        # Site settings
        settings = [
            ('site_title', 'Kathmandu Rayzrs FC | Official Football Club'),
            ('site_tagline', 'YOUR CITY. YOUR PRIDE.'),
            ('contact_email', '[Official email coming soon]'),
            ('contact_phone', '[Official phone coming soon]'),
            ('contact_address', 'Kathmandu, Nepal'),
            ('facebook', '#'),
            ('instagram', '#'),
            ('twitter', '#'),
            ('youtube', '#'),
            ('tiktok', '#'),
            ('uucc_name', 'UUCC UNIVERSAL UTILITY & COMPUTING COMPANY'),
            ('uucc_url', 'https://uucc.org.np/'),
            ('auction_date', '2026-12-26T10:00:00'),
            ('auction_enabled', '1'),
            ('auction_title', 'Player Auction'),
            ('auction_notice', 'Kathmandu Rayzrs FC will take part in the official player auction. Follow live bids and signings here.'),
            ('auction_show_bids', '1'),
            ('auction_show_bought', '1'),
        ]
        for key, value in settings:
            if not SiteSetting.query.filter_by(key=key).first():
                db.session.add(SiteSetting(key=key, value=value))


        # Ensure auction settings exist
        auction_defaults = {
            'auction_date': '2026-12-26T10:00:00',
            'auction_enabled': '1',
            'auction_title': 'Player Auction',
            'auction_notice': 'Kathmandu Rayzrs FC will take part in the official player auction. Follow live bids and signings here.',
            'auction_show_bids': '1',
            'auction_show_bought': '1',
        }
        for k, v in auction_defaults.items():
            if not SiteSetting.query.filter_by(key=k).first():
                db.session.add(SiteSetting(key=k, value=v))

        # Matches: no auto-seeded results (NFL double round-robin managed in Admin)

        # Nepal Football League — exactly 10 teams, alphabetical (replace any old list)
        nfl_team_names = sorted([
            'Birgunj All Stars FC',
            'Butwal Lumbini FC',
            'Dhangadhi FC',
            'Dharan Bulls FC',
            'FC Chitwan',
            'Jhapa FC',
            'Karnali Surkhet FC',
            'Kathmandu Rayzrs FC',
            'Lalitpur City FC',
            'Pokhara Thunders',
        ])
        # Force sync once to NFL-10 alphabetical (clears old teams)
        flag = SiteSetting.query.filter_by(key='nfl_teams_seeded').first()
        if not flag or flag.value != 'nfl10-alpha':
            LeagueStanding.query.delete()
            db.session.flush()
            for pos, team in enumerate(nfl_team_names, start=1):
                db.session.add(LeagueStanding(
                    team_name=team,
                    season='NFL 2025/26',
                    position=pos,
                    played=0, won=0, drawn=0, lost=0,
                    goals_for=0, goals_against=0, points=0,
                    is_home=(team == 'Kathmandu Rayzrs FC'),
                    is_published=True,
                ))
            if flag:
                flag.value = 'nfl10-alpha'
            else:
                db.session.add(SiteSetting(key='nfl_teams_seeded', value='nfl10-alpha'))
            print('NFL table reset: 10 teams alphabetical')

        # Double round-robin fixtures for Rayzrs (home + away vs each opponent)
        # Placeholder dates — admin edits match day/time
        # Force estimated NFL fixtures once (admin can still edit)
        flag_fx = SiteSetting.query.filter_by(key='nfl_fixtures_feb13').first()
        if not flag_fx or flag_fx.value != '1':
            Match.query.delete()
            db.session.flush()
            opponents = [t for t in nfl_team_names if t != 'Kathmandu Rayzrs FC']
            # Estimated schedule: Saturdays 15:00 home, Wednesdays 17:45 away alternating
            start = datetime(2027, 2, 13, 15, 0)  # NFL kickoff 13 Feb 2027
            i = 0
            for opp in opponents:
                home_dt = start + timedelta(days=i * 14)
                away_dt = start + timedelta(days=i * 14 + 7)
                away_dt = away_dt.replace(hour=17, minute=45)
                db.session.add(Match(
                    opponent=opp,
                    match_date=home_dt,
                    is_home=True,
                    status='upcoming',
                    competition='Nepal Football League',
                    venue='Dasharath Rangasala, Kathmandu',
                    match_report='Estimated kickoff — subject to official schedule',
                    is_published=True,
                    is_demo=False,
                ))
                db.session.add(Match(
                    opponent=opp,
                    match_date=away_dt,
                    is_home=False,
                    status='upcoming',
                    competition='Nepal Football League',
                    venue='TBC (Away)',
                    match_report='Estimated kickoff — subject to official schedule',
                    is_published=True,
                    is_demo=False,
                ))
                i += 1
            if flag_fx:
                flag_fx.value = '1'
            else:
                db.session.add(SiteSetting(key='nfl_fixtures_feb13', value='1'))
            print('NFL 2027 estimated fixtures seeded (18 matches)')

        # --- Club history (accurate verified facts only) ---
        # Matches seeded only via admin or future official data. No fabricated results.

        club_bits = [
            ('honours', 'Honours',
             'Nepal Super League|2021|Champions'),
            ('home_ground', 'Home Ground',
             'Dasharath Rangasala\nLocation: Kathmandu, Nepal\nCapacity: approx. 15,000\nHome venue of Kathmandu Rayzrs FC'),
            ('club_stats', 'Club Snapshot',
             '1|NSL Title (2021)\nFounded|2021\nNickname|The Yoddhas\nHome|Dasharath Rangasala'),
            ('timeline', 'Club Timeline',
             '2021|Founded · Inaugural Nepal Super League · Champions (1–0 vs Dhangadhi in final)\n2023|NSL Season 2 · Playoffs · 4th place\n2025|NSL Season 3'),
        ]
        for key, title, content in club_bits:
            row = ClubInfo.query.filter_by(key=key).first()
            if row:
                row.title = title
                row.content = content
            else:
                db.session.add(ClubInfo(key=key, title=title, content=content))

        # Demo News
        if News.query.count() == 0:
            news_items = [
                ('Kathmandu Rayzrs FC Secures Important Win in Nepal Super League', 'Match Report',
                 'A dominant performance at home sees The Yoddhas claim all three points in a crucial fixture.',
                 '''Kathmandu Rayzrs FC delivered an impressive performance to secure a vital victory in the Nepal Super League. 
The team showed great character and tactical discipline throughout the ninety minutes.
Goals from open play and a well-worked set piece sealed the result in front of a passionate home crowd.
Head Coach praised the squad for their work rate and unity: "We played as a team and this win is for our amazing fans."
The result strengthens our position as we continue the campaign with renewed confidence.
Support continues to grow across Kathmandu as the club builds momentum both on and off the pitch.'''),
                ('Matchday Preview: Ready for the Next Challenge', 'Matchday Preview',
                 'Everything you need to know ahead of Kathmandu Rayzrs FC\'s upcoming fixture.',
                 '''The squad is fully focused ahead of the next Nepal Super League encounter.
Training sessions have been intense with emphasis on shape, transitions and set-piece routines.
Fans are encouraged to arrive early and create the famous wall of blue support.
Tickets and membership benefits remain available through the official channels.
One Club. One Pride. Let\'s get behind the team.'''),
                ('Training Update: Squad Sharpens Ahead of Busy Schedule', 'Training Update',
                 'Behind the scenes as the team prepares for a demanding run of fixtures.',
                 '''This week\'s training has focused on recovery, tactical refinement and individual development.
The coaching staff continue to monitor player workloads carefully.
Community training sessions remain popular with young players from across the district.
Stay tuned for more updates from the training ground.'''),
                ('Club Announcement: Fan Membership Drive Opens', 'Announcement',
                 'Join the Kathmandu Rayzrs FC family and unlock exclusive benefits for the season.',
                 '''Kathmandu Rayzrs FC is proud to launch the official Fan Membership programme.
Four tiers are available – Fan, Silver, Gold and Premium – each offering unique privileges.
Members receive digital membership cards, priority access and exclusive merchandise discounts.
Register now through the official website and become part of The Yoddhas.'''),
                ('Fan Community Spotlight: The Blue Wall of Kathmandu', 'Fan Community',
                 'Celebrating the passion and loyalty of our incredible supporters.',
                 '''From the stands to the streets, Kathmandu Rayzrs FC fans continue to inspire the team.
The organised support groups create an atmosphere that makes every home match special.
We thank every supporter who travels, sings and stands with the club through every moment.
Together we are stronger. One Club. One Pride.'''),
            ]
            for i, (title, cat, excerpt, content) in enumerate(news_items):
                slug = slugify(title)
                if not News.query.filter_by(slug=slug).first():
                    db.session.add(News(
                        title=title,
                        slug=slug,
                        category=cat,
                        excerpt=excerpt,
                        content=content,
                        author='Kathmandu Rayzrs FC Media',
                        publish_date=datetime.utcnow() - timedelta(days=i*3),
                        status='published',
                        is_demo=True
                    ))

        # Product Categories
        cats = ['Jerseys', 'Training', 'Tracksuits', 'T-Shirts', 'Hoodies', 'Caps', 'Scarves', 'Accessories']
        for i, name in enumerate(cats):
            if not ProductCategory.query.filter_by(name=name).first():
                db.session.add(ProductCategory(name=name, slug=slugify(name), order=i))

        db.session.flush()

        # Demo Products
        if Product.query.count() == 0:
            products_data = [
                ('Home Jersey Set', 'Jerseys', 4499, 'Official Kathmandu Rayzrs FC Home Jersey Set. Premium quality match kit.', True),
                ('Away Jersey Set', 'Jerseys', 4499, 'Official Kathmandu Rayzrs FC Away Jersey Set. Premium quality match kit.', True),
            ]
            for name, cat_name, price, desc, featured in products_data:
                cat = ProductCategory.query.filter_by(name=cat_name).first()
                p = Product(
                    name=name,
                    slug=slugify(name),
                    description=desc,
                    price=price,
                    category_id=cat.id if cat else None,
                    stock=50,
                    is_demo=True,
                    is_active=True,
                    is_featured=featured
                )
                db.session.add(p)
                db.session.flush()
                for size in ['S', 'M', 'L', 'XL', 'XXL']:
                    db.session.add(ProductVariant(product_id=p.id, size=size, stock=15, sku=f"{p.slug[:10]}-{size}"))

        # Membership Plans
        if MembershipPlan.query.count() == 0:
            plans = [
                ('Fan', 0, 'FREE membership\nDigital membership card\nMatchday updates\nExclusive content access\nFan community access', 0),
                ('Silver', 1500, 'All Fan benefits\n10% shop discount\nPriority ticket info\nMember-only newsletters', 0),
                ('Gold', 3000, 'All Silver benefits\n15% shop discount\n1 FREE match ticket per season\nExclusive member events\nSigned digital memorabilia', 1),
                ('Premium', 5000, 'All Gold benefits\n20% shop discount\n2 FREE match tickets per season\nMeet & greet opportunities\nVIP matchday experience (limited)\nPersonalised digital card', 2),
            ]
            for i, (name, price, benefits, tickets) in enumerate(plans):
                db.session.add(MembershipPlan(
                    name=name,
                    slug=slugify(name),
                    price=price,
                    benefits=benefits,
                    free_tickets=tickets,
                    order=i,
                    is_active=True
                ))

        # Official partners (NSL 2025 + UUCC tech) — force once
        partners = [
            ('MAW Group / Yamaha', 'Title Sponsor', '', 1),
            ('Mahindra & Mahindra', 'Co-Sponsor', '', 2),
            ('Arghakhanchi Cement', 'Associate Sponsor', '', 3),
            ('HP Lubricants', 'Associate Sponsor', '', 4),
            ('SALICO Insurance', 'Insurance Partner', '', 5),
            ('Fitrite Shoes', 'Footwear Partner', '', 6),
            ('Eicher Motors', 'Transportation Partner', '', 7),
            ('Hummel International', 'Kit Partner', '', 8),
            ('Dusit International', 'Hospitality Partner', '', 9),
            ('Trexmin Studios', 'Media Partner', '', 10),
            ('UUCC – UNIVERSAL UTILITY & COMPUTING COMPANY', 'Technology Partner', 'https://uucc.org.np/', 11),
        ]
        flag_sp = SiteSetting.query.filter_by(key='sponsors_nsl_partners').first()
        if not flag_sp or flag_sp.value != '1':
            Sponsor.query.delete()
            db.session.flush()
            for name, cat, web, order in partners:
                db.session.add(Sponsor(
                    name=name,
                    category=cat,
                    website=web or None,
                    is_published=True,
                    order=order,
                ))
            if flag_sp:
                flag_sp.value = '1'
            else:
                db.session.add(SiteSetting(key='sponsors_nsl_partners', value='1'))
            print('Sponsors loaded: 11 official partners')

        # Gallery placeholders (no real images, just records)
        if GalleryImage.query.count() == 0:
            for cat in ['Matchday', 'Training', 'Fans', 'Events', 'Behind the Scenes']:
                for i in range(3):
                    db.session.add(GalleryImage(
                        title=f'{cat} Moment {i+1}',
                        category=cat,
                        image='',  # placeholder – admin will upload
                        caption=f'Demo gallery item – {cat}',
                        is_demo=True,
                        is_published=True
                    ))



        # Shop: Home + Away jersey only (deactivate everything else)
        try:
            allowed = {'Home Jersey Set', 'Away Jersey Set'}
            for p in Product.query.all():
                p.is_active = p.name in allowed
            # Ensure the two kits exist
            from utils.helpers import slugify as _slug
            for name, price, desc in [
                ('Home Jersey Set', 4499, 'Official Kathmandu Rayzrs FC Home Jersey Set. Premium quality match kit.'),
                ('Away Jersey Set', 4499, 'Official Kathmandu Rayzrs FC Away Jersey Set. Premium quality match kit.'),
            ]:
                if not Product.query.filter_by(name=name).first():
                    cat = ProductCategory.query.filter_by(name='Jerseys').first()
                    if not cat:
                        cat = ProductCategory(name='Jerseys', slug='jerseys')
                        db.session.add(cat)
                        db.session.flush()
                    db.session.add(Product(
                        name=name, slug=_slug(name), price=price, description=desc,
                        category_id=cat.id, is_active=True, is_featured=True, stock=50
                    ))
            db.session.flush()
        except Exception as e:
            print('product filter:', e)

        # Update existing membership plans (Fan free, tickets)
        for name, price, tickets in [('Fan', 0, 0), ('Silver', 1500, 0), ('Gold', 3000, 1), ('Premium', 5000, 2)]:
            plan = MembershipPlan.query.filter_by(name=name).first()
            if plan:
                plan.price = price
                if hasattr(plan, 'free_tickets'):
                    plan.free_tickets = tickets


        # --- NSL 2025 squad (Wikipedia as of 3 Apr 2025) — force refresh once ---
        nsl_2025_squad = [
            # GK
            dict(name='Cheikh Gueye', number=16, position='Goalkeeper (GK)', nationality='Senegal', order=1),
            dict(name='Mausam Lungeli Magar', number=21, position='Goalkeeper (GK)', nationality='Nepal', order=2),
            dict(name='Abhishek Baral', number=27, position='Goalkeeper (GK)', nationality='Nepal', order=3),
            # DF
            dict(name='Bakary Mane', number=3, position='Defender (DF)', nationality='Senegal', order=10),
            dict(name='Alizhon Alizhonov', number=4, position='Centre Back (CB)', nationality='Uzbekistan', order=11),
            dict(name='Kuldip Karki', number=5, position='Defender (DF)', nationality='Nepal', order=12, career='Team Captain · NSL 2025'),
            dict(name='Puskar Khadka', number=6, position='Defender (DF)', nationality='Nepal', order=13),
            dict(name='Kamal Shrestha', number=13, position='Defender (DF)', nationality='Nepal', order=14),
            dict(name='Sandesh Khatri', number=14, position='Defender (DF)', nationality='Nepal', order=15),
            dict(name='Diwakar Chaudhary', number=23, position='Centre Back (CB)', nationality='Nepal', order=16),
            dict(name='Anjal Maharjan', number=26, position='Defender (DF)', nationality='Nepal', order=17),
            dict(name='Bharat Chaudhary', number=33, position='Defender (DF)', nationality='Nepal', order=18),
            # MF
            dict(name='Dipesh Gurung', number=8, position='Central Midfielder (CM)', nationality='Nepal', order=20),
            dict(name='Pemba Dorje Lama', number=12, position='Midfielder (MF)', nationality='Nepal', order=21),
            dict(name='Dinesh Henjan', number=15, position='Midfielder / Winger', nationality='Nepal', order=22),
            dict(name='Vincent Koziello', number=20, position='Central Midfielder (CM)', nationality='France', order=23),
            dict(name='Rohan Karki', number=32, position='Midfielder (MF)', nationality='Nepal', order=24, career='Marquee player · NSL 2025'),
            # FW
            dict(name='Gillespye Jung Karki', number=7, position='Forward (FW)', nationality='Nepal', order=30),
            dict(name='Ashish Chapagain', number=9, position='Forward (FW)', nationality='Nepal', order=31),
            dict(name='Previous Sunuwar', number=10, position='Forward (FW)', nationality='Nepal', order=32),
            dict(name='Amadou Macky Diop', number=11, position='Forward (FW)', nationality='Senegal', order=33),
            dict(name='Mohamed Buya Turay', number=77, position='Striker (ST)', nationality='Sierra Leone', order=34),
        ]
        flag_pl = SiteSetting.query.filter_by(key='squad_nsl_2025').first()
        if not flag_pl or flag_pl.value != '1':
            Player.query.delete()
            db.session.flush()
            for i, pl in enumerate(nsl_2025_squad):
                db.session.add(Player(
                    name=pl['name'],
                    number=pl.get('number'),
                    position=pl.get('position'),
                    nationality=pl.get('nationality', 'Nepal'),
                    career=pl.get('career', 'NSL 2025 squad'),
                    is_published=True,
                    order=pl.get('order', i),
                ))
            if flag_pl:
                flag_pl.value = '1'
            else:
                db.session.add(SiteSetting(key='squad_nsl_2025', value='1'))
            print('NSL 2025 squad loaded (%d players)' % len(nsl_2025_squad))

        # Top performers — permanently disabled (no seed)
        try:
            from models import TopPerformer
            TopPerformer.query.delete()
            db.session.flush()
            print('Top performers cleared')
        except Exception as e:
            print('top performers clear:', e)



        # Leadership — publicly named roles only
        if True:  # always refresh leadership branding
            leaders = [
                # Verified public roles (Kathmandu Rayzrs FC)
                dict(name='Vishnu Agarwal', position='Owner', section='Executive Board', order=1,
                     bio='Owner · MAW Group (Yamaha Nepal).'),
                dict(name='Cabinet Shrestha', position='Owner', section='Executive Board', order=2,
                     bio='Owner of Kathmandu Rayzrs FC.'),
                dict(name='Rahul Agrawal', position='Owner', section='Executive Board', order=3,
                     bio='Owner of Kathmandu Rayzrs FC.'),
                dict(name='Piyush Neupane', position='CEO', section='Executive Board', order=4,
                     bio='Chief Executive Officer.'),
                dict(name='Utsav Shakya', position='Team Manager', section='Executive Board', order=5,
                     bio='Team Manager.'),
                # Coaching (publicly reported)
                dict(name='Patrick De Wilde', position='Head Coach', section='Advisory Council', order=10,
                     bio='Head Coach · Kathmandu Rayzrs FC.'),
                dict(name='Meghraj KC', position='Assistant Coach', section='Advisory Council', order=11,
                     bio='Assistant Coach · Kathmandu Rayzrs FC.'),
                # UUCC — Official Technology Partner
                dict(name='UUCC UNIVERSAL UTILITY & COMPUTING COMPANY', position='Video Editor', section='Technical Team', order=20,
                     bio='Creates match highlights, fan videos and official club media for Kathmandu Rayzrs FC.'),
                dict(name='UUCC UNIVERSAL UTILITY & COMPUTING COMPANY', position='UI/UX Designer', section='Technical Team', order=21,
                     bio='Designs the look and feel of the Kathmandu Rayzrs FC website and fan experience.'),
                dict(name='UUCC UNIVERSAL UTILITY & COMPUTING COMPANY', position='Full Stack Developer', section='Technical Team', order=22,
                     bio='Builds website features: shop, membership, news, gallery and admin tools.'),
                dict(name='UUCC UNIVERSAL UTILITY & COMPUTING COMPANY', position='Full Stack Engineer', section='Technical Team', order=23,
                     bio='Platform architecture, performance, security and deployments.'),
            ]
            for L in leaders:
                existing = Leadership.query.filter_by(name=L['name'], position=L['position']).first()
                if existing:
                    existing.is_published = True
                    existing.section = L['section']
                    existing.order = L['order']
                    if L.get('bio'):
                        existing.bio = L['bio']
                else:
                    db.session.add(Leadership(
                        name=L['name'], position=L['position'], section=L['section'],
                        order=L['order'], is_published=True,
                        bio=L.get('bio', '')
                    ))
            print('Leadership seeded')

        # Ensure coaches are Advisory Council; UUCC stays Technical Team
        for coach_name, pos in [
            ('Patrick De Wilde', 'Head Coach'),
            ('Meghraj KC', 'Assistant Coach'),
        ]:
            c = Leadership.query.filter_by(name=coach_name).first()
            if c:
                c.section = 'Advisory Council'
                c.position = pos
                c.is_published = True

        # Remove any leftover Jhapa-era leadership names if still in DB
        for bad_name in ['Arpan Bikram Khadka', 'Sujan Gautam', 'Bikram Thapa', 'Prabesh Katuwal', 'Kumar Giri', 'Min Basnet']:
            for row in Leadership.query.filter_by(name=bad_name).all():
                db.session.delete(row)

        # Keep only 4 UUCC technical roles
        for extra in Leadership.query.filter_by(section='Technical Team', position='Assistant Editor').all():
            db.session.delete(extra)


        db.session.commit()
        
        # Digital Museum / Legends / All-Time XI (documented notable names; admin can edit photos)
        try:
            from models import MuseumItem, ClubLegend, AllTimeXI
            if ClubLegend.query.count() == 0:
                legends = [
                    dict(name='Anjan Bista', role='Forward', era='NSL 2023', category='Hall of Fame',
                         achievement='Marquee player / captain for NSL debut campaign (public records).',
                         current_club='', order=1),
                    dict(name='Laken Limbu', role='Midfielder', era='NSL 2025', category='Hall of Fame',
                         achievement='Team captain · Nepal national team · NSL S3 goalscorer.',
                         current_club='Kathmandu Rayzrs FC', order=2),
                    dict(name='Oriol Mohedano', role='Coach', era='NSL 2023', category='Where Are They Now',
                         achievement='Head coach NSL 2023 (Oct–Dec 2023).',
                         current_club='', order=10),
                    dict(name='Patrick De Wilde', role='Coach', era='NSL', category='Hall of Fame',
                         achievement='Head coach NSL Season 3 (2025).',
                         current_club='Kathmandu Rayzrs FC', order=5),
                ]
                for L in legends:
                    db.session.add(ClubLegend(**L, is_published=True))
            # All-Time XI — best documented names (only seed if empty so admin edits persist)
            xi = [
                # 4-3-3 style notable XI
                ('GK', 1, 'Stefan Cupic', 25, 'NSL 2023 · 8 apps · 5 clean sheets · Best XI'),
                ('RB', 2, 'Chhiring Lama', 4, '2023–25 · two-era defender'),
                ('CB', 3, 'Azamat Abdullaev', 6, 'NSL 2025 · centre-back'),
                ('CB', 4, 'Samandar Ochilov', 20, 'NSL 2023 · foreign CB'),
                ('LB', 5, 'Amit Tamang', None, '2022 inaugural · left-back'),
                ('CM', 6, 'Laken Limbu', 10, 'Captain · 2022–25 · club identity'),
                ('CM', 7, 'Abinash Syangtan', 8, 'NSL midfielder · 2025 regular'),
                ('AM', 8, 'Lazar Arsic', 11, 'NSL S3 · goals + creativity'),
                ('LW', 9, 'Anjan Bista', 7, 'First marquee player · 2022–23'),
                ('ST', 10, 'Alhaji Gero', 9, 'NSL S3 top scorer'),
                ('RW', 11, 'Messouke Oloumou', None, '2021 NSL Final goalscorer · inaugural champions'),
            ]
            if AllTimeXI.query.count() == 0:
                for pos, order, name, num, note in xi:
                    db.session.add(AllTimeXI(
                        position=pos, slot=order, name=name, number=num, note=note,
                        order=order, is_published=True
                    ))
                print('All-Time XI seeded')
            if MuseumItem.query.count() == 0:
                db.session.add(MuseumItem(
                    title='Nepal Super League Champions 2021',
                    category='Trophy', year='2021',
                    description='Inaugural Nepal Super League champions — defeated Dhangadhi FC 1–0 in the final at Dasharath Rangasala.',
                    order=1, is_published=True
                ))
                db.session.add(MuseumItem(
                    title='NSL Fair Play Award — Season 3',
                    category='Trophy', year='2025',
                    description='Kathmandu Rayzrs FC named Fair Play Award winners in NSL Season 3.',
                    order=2, is_published=True
                ))
            # Stadium capacity note
            hg = ClubInfo.query.filter_by(key='home_ground').first()
            if hg:
                hg.content = 'Dasharath Rangasala\nLocation: Kathmandu, Nepal\nCapacity: approx. 15,000\nHome venue of Kathmandu Rayzrs FC'
            print('Museum / Legends / XI seeded')
        except Exception as e:
            print('museum seed:', e)

        
        # Expand Hall of Fame profiles (documented)
        try:
            from models import ClubLegend
            profiles = [
                dict(name='Anjan Bista', role='Player', position='LW / CF', nationality='Nepal', era='2022, 2023',
                     achievement='Kathmandu Rayzrs FC first marquee player', awards='Marquee player NSL debut era',
                     appearances='6*', goals='1*', tags='Players,Club Legends', biography='Inaugural marquee player and major star for Kathmandu Rayzrs FC NSL campaigns.', order=1),
                dict(name='Laken Limbu', role='Captain', position='Central Midfielder', nationality='Nepal', era='2022, 2023, 2024/25',
                     achievement='Club captain · long-term Kathmandu Rayzrs FC identity', awards='Captain / marquee',
                     appearances='6*', goals='1*', tags='Players,Captains,Club Legends', biography='Consistent Kathmandu Rayzrs FC midfielder from inaugural era through 2025 captaincy.', order=2),
                dict(name='Stefan Cupic', role='Player', position='Goalkeeper', nationality='Serbia', era='2023',
                     achievement='NSL 2023 Best XI goalkeeper (media)', awards='NSL 2023 Best XI · 5 clean sheets',
                     appearances='8', goals='0', tags='Players,International,Club Legends', biography='Serbian goalkeeper with 8 appearances and 5 clean sheets in NSL 2023.', order=5),
                dict(name='Alhaji Gero', role='Player', position='Centre-Forward', nationality='Nigeria', era='2024/25',
                     achievement='NSL Season 3 goalscorer', appearances='6*', goals='1*', tags='Players,International',
                     biography='Nigerian centre-forward, NSL S3 foreign attacking option.', order=6),
                dict(name='Lazar Arsic', role='Player', position='Attacking Midfielder', nationality='Serbia', era='2024/25',
                     achievement='NSL Season 3 goalscorer', appearances='6*', goals='1*', assists='1*', tags='Players,International',
                     biography='Serbian attacking midfielder, key foreign creative player NSL S3.', order=7),
                dict(name='Patrick De Wilde', role='Coach', position='Head Coach', nationality='Belgium', era='NSL',
                     achievement='Head coach of Kathmandu Rayzrs FC', tags='Coaches', biography='Head Coach of Kathmandu Rayzrs FC.', order=8),
            ]
            for p in profiles:
                row = ClubLegend.query.filter_by(name=p['name']).first()
                if not row:
                    row = ClubLegend(name=p['name'])
                    db.session.add(row)
                for k, v in p.items():
                    if k != 'name' and v is not None:
                        setattr(row, k, v)
                row.category = 'Hall of Fame'
                row.is_published = True
            # Always refresh season table content
            st = ClubInfo.query.filter_by(key='season_table').first()
            if st:
                st.content = '2021|Nepal Super League|Champions\n2023|Nepal Super League|4th (Playoffs)\n2025|Nepal Super League Season 3'
            print('Hall of Fame profiles updated')
        except Exception as e:
            print('hof profiles:', e)

        
        # Photo auto-fetch only via Admin → Players → Auto-fetch (avoids Vercel timeout)

        
        # Clear unreliable auto-fetched photos (DDG logos / wrong faces)
        try:
            cleared = 0
            for pl in Player.query.all():
                if not pl.photo:
                    continue
                p = str(pl.photo).lower()
                # Keep Cloudinary and local uploads
                if 'cloudinary.com' in p or p.startswith('/uploads/') or 'res.cloudinary' in p:
                    continue
                # Drop external scrape results that are often wrong
                if any(x in p for x in (
                    'duckduckgo', 'external-content', 'bing.com', 'google',
                    'lalitpur', 'logo', 'wikimedia.org/wikipedia/commons'
                )):
                    # keep only if clearly a person cutout from sportsdb
                    if 'thesportsdb.com' in p:
                        continue
                    pl.photo = None
                    cleared += 1
                elif p.startswith('http') and 'thesportsdb.com' not in p and 'wikipedia' not in p:
                    pl.photo = None
                    cleared += 1
            if cleared:
                db.session.commit()
            print('Cleared bad auto photos:', cleared)
        except Exception as e:
            print('clear photos:', e)

        print('Database seeded successfully.')
