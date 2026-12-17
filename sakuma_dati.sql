-- Izdomāti sākuma dati: 4 meistari, 7 pakalpojumi, 18 pieraksti.

INSERT INTO meistari (vards, specializacija, darba_sakums, darba_beigas) VALUES
  ('Anna',    'Sieviešu griezumi',   '09:00', '17:00'),
  ('Mārtiņš', 'Vīriešu griezumi',    '10:00', '18:00'),
  ('Elīna',   'Krāsošana',           '09:00', '18:00'),
  ('Roberts', 'Bārdas un griezumi',  '12:00', '20:00');

INSERT INTO pakalpojumi (nosaukums, ilgums_min, cena_centi) VALUES
  ('Sieviešu matu griešana',  60, 3500),
  ('Vīriešu matu griešana',   30, 2000),
  ('Bērnu matu griešana',     30, 1500),
  ('Matu krāsošana',         120, 7500),
  ('Matu ieveidošana',        60, 3000),
  ('Bārdas kopšana',          30, 1500),
  ('Griezums un bārda',       60, 3200);

-- Pierakstu datumus rēķina no šodienas: 1. darba diena ir nākamā diena, kas nav svētdiena.
-- Ilgumu un cenu paņem no tabulas pakalpojumi.
WITH darba_dienas AS (
  SELECT d::date AS datums, row_number() OVER (ORDER BY d) AS nr
  FROM generate_series(CURRENT_DATE + 1, CURRENT_DATE + 14, INTERVAL '1 day') AS d
  WHERE extract(isodow FROM d) <> 7
),
saraksts (diena, laiks, meistars, pakalpojums, klients) AS (
  VALUES
    (1, TIME '09:00', 'Anna',    'Sieviešu matu griešana', 'Laura'),
    (1, TIME '11:00', 'Anna',    'Matu ieveidošana',       'Kristīne'),
    (1, TIME '14:00', 'Anna',    'Bērnu matu griešana',    'Emīls'),
    (1, TIME '10:00', 'Mārtiņš', 'Vīriešu matu griešana',  'Andris'),
    (1, TIME '13:30', 'Mārtiņš', 'Griezums un bārda',      'Edgars'),
    (1, TIME '09:00', 'Elīna',   'Matu krāsošana',         'Ilze'),
    (1, TIME '12:30', 'Roberts', 'Bārdas kopšana',         'Juris'),
    (2, TIME '10:00', 'Anna',    'Sieviešu matu griešana', 'Zane'),
    (2, TIME '11:30', 'Mārtiņš', 'Vīriešu matu griešana',  'Toms'),
    (2, TIME '13:00', 'Elīna',   'Matu krāsošana',         'Agnese'),
    (3, TIME '09:30', 'Anna',    'Matu ieveidošana',       'Dace'),
    (3, TIME '12:00', 'Mārtiņš', 'Vīriešu matu griešana',  'Kārlis'),
    (3, TIME '15:00', 'Roberts', 'Griezums un bārda',      'Raivis'),
    (3, TIME '17:00', 'Roberts', 'Bārdas kopšana',         'Oskars'),
    (4, TIME '10:00', 'Elīna',   'Matu krāsošana',         'Līga'),
    (4, TIME '15:00', 'Anna',    'Sieviešu matu griešana', 'Santa'),
    (5, TIME '16:00', 'Roberts', 'Vīriešu matu griešana',  'Aigars'),
    (6, TIME '11:00', 'Elīna',   'Matu ieveidošana',       'Inese')
)
INSERT INTO pieraksti (meistara_id, pakalpojuma_id, klients, sakums, beigas, cena_centi)
SELECT m.id, p.id, s.klients,
       d.datums + s.laiks,
       d.datums + s.laiks + p.ilgums_min * INTERVAL '1 minute',
       p.cena_centi
FROM saraksts s
JOIN darba_dienas d ON d.nr = s.diena
JOIN meistari m     ON m.vards = s.meistars
JOIN pakalpojumi p  ON p.nosaukums = s.pakalpojums
ORDER BY s.diena, s.laiks;
