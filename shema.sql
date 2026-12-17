-- Frizētavas pierakstu datubāze (PostgreSQL).
-- Naudu glabā centos. Laiki ir Latvijas laiks.

CREATE TABLE meistari (
  id              INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  vards           TEXT NOT NULL UNIQUE,
  specializacija  TEXT NOT NULL,
  darba_sakums    TIME NOT NULL,
  darba_beigas    TIME NOT NULL,
  CHECK (darba_beigas > darba_sakums)
);

CREATE TABLE pakalpojumi (
  id          INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  nosaukums   TEXT NOT NULL UNIQUE,
  ilgums_min  INTEGER NOT NULL CHECK (ilgums_min BETWEEN 30 AND 240 AND ilgums_min % 30 = 0),
  cena_centi  INTEGER NOT NULL CHECK (cena_centi > 0)
);

-- Viens pieraksts = viens klients pie viena meistara uz vienu pakalpojumu.
-- REFERENCES neļauj izdzēst meistaru vai pakalpojumu, kuram ir pieraksti.
CREATE TABLE pieraksti (
  id              INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  meistara_id     INTEGER NOT NULL REFERENCES meistari (id),
  pakalpojuma_id  INTEGER NOT NULL REFERENCES pakalpojumi (id),
  klients         TEXT NOT NULL CHECK (char_length(klients) BETWEEN 2 AND 40),
  sakums          TIMESTAMP NOT NULL,
  beigas          TIMESTAMP NOT NULL,
  cena_centi      INTEGER NOT NULL,  -- cena pieraksta brīdī
  statuss         TEXT NOT NULL DEFAULT 'aktīvs' CHECK (statuss IN ('aktīvs', 'atcelts')),
  CHECK (beigas > sakums),

  -- Aizsardzība pret dubultu rezervāciju: vienam meistaram divu aktīvu pierakstu
  -- laiki nedrīkst pārklāties (&& nozīmē "pārklājas"). To pārbauda pati datubāze,
  -- tāpēc tas darbojas arī tad, ja divi klienti nospiež pogu vienlaikus.
  CONSTRAINT nav_dubultas_rezervacijas EXCLUDE USING gist (
    int4range(meistara_id, meistara_id, '[]') WITH &&,
    tsrange(sakums, beigas) WITH &&
  ) WHERE (statuss = 'aktīvs')
);

CREATE INDEX pieraksti_sakums ON pieraksti (sakums);
