"""trouver_extrait: verbatim citation check, on made-up paragraphs only (Q37)."""

from seance_publique.corpus import Point
from seance_publique.verification import trouver_extrait


def point(*paragraphes: str, slug: str = "a") -> Point:
    return Point(
        id=f"fictiville/decisions/3-mars-2031-19-30/{slug}",
        seance_id="fictiville/3-mars-2031-19-30",
        numero=1,
        intitule="Intitulé fictif",
        paragraphes=list(paragraphes),
        url=f"https://example.org/{slug}",
    )


def test_exact_passage_is_found_with_its_position():
    p = point(
        "Le conseil approuve le budget de la commune fictive.",
        "Article 2 : la présente décision est transmise au collège des bourgmestre.",
    )
    extrait = trouver_extrait(p, "la présente décision est transmise au collège")
    assert extrait is not None
    assert extrait.texte == "la présente décision est transmise au collège"
    assert extrait.paragraphe == 1
    assert p.texte[extrait.debut : extrait.fin] == extrait.texte
    assert extrait.debut == len(p.paragraphes[0]) + 2 + len("Article 2 : ")
    assert extrait.nb_mots == 7


def test_case_is_ignored_but_the_corpus_text_is_returned():
    p = point("Le Conseil communal APPROUVE le règlement.")
    extrait = trouver_extrait(p, "le conseil communal approuve")
    assert extrait is not None
    assert extrait.texte == "Le Conseil communal APPROUVE"


def test_curly_and_straight_apostrophes_match_each_other():
    p = point("L’école communale et l‘accueil extrascolaire de l'entité.")
    extrait = trouver_extrait(p, "L'école communale et l'accueil extrascolaire de l’entité")
    assert extrait is not None
    assert extrait.texte == "L’école communale et l‘accueil extrascolaire de l'entité"


def test_dashes_and_ellipsis_are_unified():
    p = point("Travaux – phase 1 — voirie et égouttage…")
    extrait = trouver_extrait(p, "Travaux - phase 1 - voirie et égouttage...")
    assert extrait is not None
    assert extrait.texte == "Travaux – phase 1 — voirie et égouttage…"


def test_any_unicode_space_or_line_break_matches_a_single_space():
    p = point("Montant de 1 500 euros TVAC.")
    extrait = trouver_extrait(p, "Montant de 1 500 \n euros\tTVAC")
    assert extrait is not None
    assert extrait.texte == "Montant de 1 500 euros TVAC"


def test_passage_may_span_two_paragraphs():
    p = point("Premier alinéa fictif.", "Article 1er : le collège est chargé.", "Fin.")
    extrait = trouver_extrait(p, "Premier alinéa fictif. Article 1er : le collège")
    assert extrait is not None
    assert extrait.texte == "Premier alinéa fictif.\n\nArticle 1er : le collège"
    assert extrait.paragraphe == 0


def test_quotes_are_unified_and_spaces_around_them_ignored():
    p = point("Le projet « Cœur de village » est approuvé, dit “ le plan ”.")
    extrait = trouver_extrait(p, 'Le projet "Cœur de village" est approuvé, dit «le plan»')
    assert extrait is not None
    assert extrait.texte == "Le projet « Cœur de village » est approuvé, dit “ le plan ”"


def test_passage_from_another_point_is_rejected():
    budget = point("Le conseil approuve le budget 2031.", slug="budget")
    ecoles = point("Le conseil approuve le règlement des écoles.", slug="ecoles")
    assert trouver_extrait(ecoles, "le règlement des écoles") is not None
    assert trouver_extrait(budget, "le règlement des écoles") is None


def test_a_single_changed_word_is_rejected():
    p = point("Le conseil approuve le budget 2031.")
    assert trouver_extrait(p, "Le conseil adopte le budget 2031") is None


def test_blank_passage_is_rejected():
    p = point("Le conseil approuve le budget 2031.")
    assert trouver_extrait(p, "") is None
    assert trouver_extrait(p, "  \n") is None


def mots(n: int) -> str:
    return " ".join(f"mot{i}" for i in range(n))


def test_eighty_words_is_the_maximum():
    p = point(mots(100))
    assert trouver_extrait(p, mots(80)) is not None
    assert trouver_extrait(p, mots(81)) is None


def test_words_are_counted_on_the_comparison_form():
    p = point("Le projet « Cœur de village » est approuvé.")
    extrait = trouver_extrait(p, "Le projet « Cœur de village » est approuvé")
    assert extrait is not None
    assert extrait.nb_mots == 7


def test_passage_under_five_words_is_accepted_but_flagged():
    p = point("Article 1er : le conseil approuve le budget.")
    court = trouver_extrait(p, "le conseil approuve le")
    assert court is not None and court.court
    normal = trouver_extrait(p, "le conseil approuve le budget")
    assert normal is not None and not normal.court


def test_first_occurrence_is_returned():
    p = point("Article 1er : le collège exécute.", "Article 1er : le conseil approuve.")
    extrait = trouver_extrait(p, "Article 1er")
    assert extrait is not None
    assert (extrait.debut, extrait.paragraphe) == (0, 0)


def test_spaces_around_the_passage_are_ignored():
    p = point("Le conseil approuve le budget 2031.")
    extrait = trouver_extrait(p, "  le budget 2031 \n")
    assert extrait is not None
    assert extrait.texte == "le budget 2031"


def test_positions_survive_characters_that_lengthen_when_lowercased():
    # "İ".lower() is two characters: offsets must still point into the corpus.
    p = point("Jumelage avec İzmir et Lüneburg approuvé.")
    extrait = trouver_extrait(p, "avec İZMIR et LÜNEBURG")
    assert extrait is not None
    assert extrait.texte == "avec İzmir et Lüneburg"


def test_passage_starting_inside_a_word_is_rejected():
    # "approuve" inside "désapprouve": accepting it would invert the meaning.
    p = point("Le conseil désapprouve le budget de la commune fictive.")
    assert trouver_extrait(p, "approuve le budget") is None


def test_passage_ending_inside_a_word_is_rejected():
    p = point("Le conseil approuve le budget de la commune fictive.")
    assert trouver_extrait(p, "Le conseil approuve le bud") is None


def test_number_inside_a_larger_number_is_rejected():
    p = point("Montant de 11 500 euros.")
    assert trouver_extrait(p, "1 500 euros") is None


def test_occurrence_inside_a_word_is_skipped_for_a_later_whole_word_one():
    p = point("Le collège désapprouve le budget.", "Le conseil approuve le budget.")
    extrait = trouver_extrait(p, "approuve le budget")
    assert extrait is not None
    assert extrait.paragraphe == 1
    assert p.texte[extrait.debut - 1] == " "


def test_word_after_an_apostrophe_or_before_punctuation_is_a_whole_word():
    p = point("L'école communale, rue de l'Église.")
    extrait = trouver_extrait(p, "école communale")
    assert extrait is not None
    assert extrait.texte == "école communale"
