USE social_media_analysis;

INSERT INTO social_media_platform (platform_id, name) VALUES
(1, 'Instagram'),
(2, 'Facebook'),
(3, 'X'),
(4, 'TikTok');

INSERT INTO person (person_id, first_name, last_name, country_of_birth, country_of_residence, age, gender) VALUES
(1, 'Maya', 'Rivera', 'Colombia', 'United States', 27, 'Female'),
(2, 'Jordan', 'Lee', 'United States', 'United States', 31, 'Nonbinary'),
(3, 'Carlos', 'Martinez', 'Mexico', 'Mexico', 42, 'Male'),
(4, 'Aisha', 'Khan', 'Pakistan', 'United Kingdom', 24, 'Female');

INSERT INTO social_media_account (
    account_id, platform_id, username, person_id, first_name, last_name,
    country_of_birth, country_of_residence, age, gender, verified
) VALUES
(1, 1, 'maya_green', 1, 'Maya', 'Rivera', 'Colombia', 'United States', 27, 'Female', TRUE),
(2, 3, 'maya_reports', 1, 'Maya', 'Rivera', 'Colombia', 'United States', 27, 'Female', FALSE),
(3, 2, 'jordan.citydata', 2, 'Jordan', 'Lee', 'United States', 'United States', 31, 'Nonbinary', TRUE),
(4, 4, 'carlos_recycles', 3, 'Carlos', 'Martinez', 'Mexico', 'Mexico', 42, 'Male', FALSE),
(5, 1, 'aisha_maps', 4, 'Aisha', 'Khan', 'Pakistan', 'United Kingdom', 24, 'Female', FALSE),
(6, 3, 'urban_policy_now', NULL, NULL, NULL, NULL, NULL, NULL, NULL, TRUE);

INSERT INTO post (
    post_id, platform_id, username, text_content, posted_at, city, state, country,
    likes, dislikes, has_multimedia, multimedia_url, repost_of_post_id
) VALUES
(1, 1, 'maya_green',
 'Community gardens are becoming one of the most practical ways to fight food waste while giving neighborhoods more control over local nutrition.',
 '2026-04-20 09:30:00', 'Dallas', 'Texas', 'United States', 245, 4, TRUE,
 'https://example.com/community-garden-photo', NULL),

(2, 3, 'maya_reports',
 'New city proposal would increase funding for waste sorting education, but residents are asking how the policy will be enforced in apartment complexes.',
 '2026-04-21 14:45:00', 'Dallas', 'Texas', 'United States', 114, 18, FALSE,
 NULL, NULL),

(3, 2, 'jordan.citydata',
 'Transit data shows weekend ridership rising downtown, especially near public markets and event corridors.',
 '2026-04-22 18:15:00', 'Austin', 'Texas', 'United States', 88, 2, FALSE,
 NULL, NULL),

(4, 4, 'carlos_recycles',
 'Glass bottle collection is still one of the hardest recycling routes because weight, distance, and facility access all raise costs.',
 '2026-04-23 11:00:00', 'Medellin', 'Antioquia', 'Colombia', 502, 12, TRUE,
 'https://example.com/glass-route-video', NULL),

(5, 1, 'aisha_maps',
 'Mapping local disposal points can make sustainability work less confusing, especially when residents do not know where special materials should go.',
 '2026-04-24 16:10:00', 'London', NULL, 'United Kingdom', 173, 3, TRUE,
 'https://example.com/recycling-map', NULL),

(6, 3, 'urban_policy_now',
 'Repost: Glass bottle collection is still one of the hardest recycling routes because weight, distance, and facility access all raise costs.',
 '2026-04-23 11:05:00', 'Medellin', 'Antioquia', 'Colombia', 750, 34, FALSE,
 NULL, 4),

(7, 3, 'maya_reports',
 'Food access conversations need to include price, culture, allergies, and transit, not just calories.',
 '2026-04-25 08:40:00', 'Dallas', 'Texas', 'United States', 309, 7, FALSE,
 NULL, NULL),

(8, 2, 'jordan.citydata',
 'A small change in how posts are classified can strongly affect sentiment dashboards, which is why partial results and field completion tracking matter.',
 '2026-04-26 13:20:00', 'Austin', 'Texas', 'United States', 61, 1, FALSE,
 NULL, NULL);

INSERT INTO institute (institute_id, name) VALUES
(1, 'SMU Data Systems Lab'),
(2, 'Urban Sustainability Institute');

INSERT INTO project (
    project_id, name, manager_first_name, manager_last_name, institute_id, start_date, end_date
) VALUES
(1, 'Urban Recycling Sentiment Study', 'Elena', 'Garcia', 2, '2026-04-01', '2026-06-01'),
(2, 'Food Access and Public Health Text Analysis', 'Daniel', 'Nguyen', 1, '2026-04-10', '2026-05-15');

INSERT INTO project_field (field_id, project_id, field_name) VALUES
(1, 1, 'sentiment'),
(2, 1, 'policy relevance'),
(3, 1, 'material mentioned'),
(4, 1, 'estimated urgency'),
(5, 2, 'sentiment'),
(6, 2, 'health topic'),
(7, 2, 'accessibility concern');

INSERT INTO project_post (project_id, post_id) VALUES
(1, 2),
(1, 4),
(1, 5),
(1, 6),
(1, 8),
(2, 1),
(2, 7),
(2, 8);

INSERT INTO analysis_result (project_id, post_id, field_id, value) VALUES
(1, 2, 1, 'neutral'),
(1, 2, 2, 'high'),
(1, 4, 1, 'negative'),
(1, 4, 2, 'medium'),
(1, 4, 3, 'glass'),
(1, 4, 4, 'high'),
(1, 5, 1, 'positive'),
(1, 5, 3, 'special disposal materials'),
(1, 6, 1, 'negative'),
(1, 6, 3, 'glass'),
(1, 8, 2, 'low'),
(2, 1, 1, 'positive'),
(2, 1, 2, 'nutrition'),
(2, 7, 1, 'neutral'),
(2, 7, 2, 'food access'),
(2, 7, 3, 'price and culture'),
(2, 8, 1, 'neutral');
