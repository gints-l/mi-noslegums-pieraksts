-- Kurš meistars kuru pakalpojumu veic.
-- Vienam meistaram ir vairāki pakalpojumi, un vienu pakalpojumu var veikt vairāki meistari,
-- tāpēc vajadzīga atsevišķa saistību tabula.

CREATE TABLE meistaru_pakalpojumi (
  meistara_id     INTEGER NOT NULL REFERENCES meistari (id),
  pakalpojuma_id  INTEGER NOT NULL REFERENCES pakalpojumi (id),
  PRIMARY KEY (meistara_id, pakalpojuma_id)
);

INSERT INTO meistaru_pakalpojumi (meistara_id, pakalpojuma_id)
SELECT m.id, p.id
FROM (VALUES
  ('Anna',    'Sieviešu matu griešana'),
  ('Anna',    'Bērnu matu griešana'),
  ('Anna',    'Matu ieveidošana'),
  ('Mārtiņš', 'Vīriešu matu griešana'),
  ('Mārtiņš', 'Bērnu matu griešana'),
  ('Mārtiņš', 'Bārdas kopšana'),
  ('Mārtiņš', 'Griezums un bārda'),
  ('Elīna',   'Matu krāsošana'),
  ('Elīna',   'Matu ieveidošana'),
  ('Roberts', 'Vīriešu matu griešana'),
  ('Roberts', 'Bārdas kopšana'),
  ('Roberts', 'Griezums un bārda')
) AS s (meistars, pakalpojums)
JOIN meistari m    ON m.vards = s.meistars
JOIN pakalpojumi p ON p.nosaukums = s.pakalpojums;
