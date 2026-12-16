"""Journaux locaux des essais et corrections. Options : --a-regarder (cible), --attendu (référence), --consigne-version (version). Différences : ++texte++ ajouté, ~~texte~~ retiré. Utiliser --help pour les commandes."""
import importlib.machinery
import importlib.util
import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
ICI = os.path.dirname(os.path.abspath(__file__))
_chargeur = importlib.machinery.SourceFileLoader('boucle', os.path.join(ICI, '..', 'bin', 'boucle'))
_spec = importlib.util.spec_from_loader('boucle', _chargeur)
boucle = importlib.util.module_from_spec(_spec)
_chargeur.exec_module(boucle)

def lance(*args):
    out = io.StringIO()
    with redirect_stdout(out):
        code = boucle.main(list(args))
    return (code, out.getvalue())

class Boucle(unittest.TestCase):

    def setUp(self):
        self.d = tempfile.mkdtemp()
        os.environ['ATELIER_IA'] = os.path.join(self.d, 'pas-d-atelier')

    def test_ses_mots_ne_se_coupent_pas(self):
        code, _ = lance('note', '--portee', 'cet-agent', '--mots', 'ça […] pas pris', '--corrige', 'facon', '--famille', 'oubli', '--projet', self.d)
        self.assertEqual(code, 2)
        self.assertEqual(boucle.lignes(self.d), [])

    def test_une_correction_reste_visible_jusqu_a_sa_place(self):
        lance('note', '--portee', 'cet-agent', '--mots', 'livrer plus', '--corrige', 'sortie', '--famille', 'francais', '--projet', self.d)
        code, sortie = lance('a-ranger', '--projet', self.d)
        self.assertEqual(code, 1)
        self.assertIn('C1', sortie)
        code, _ = lance('range', '--ou', 'banque/formules-usees.md', '--comme', 'controle', '--projet', self.d)
        self.assertEqual(code, 0)
        self.assertEqual(lance('a-ranger', '--projet', self.d)[0], 0)

    def test_range_une_correction_precise(self):
        lance('note', '--portee', 'cet-agent', '--mots', 'a', '--corrige', 'sortie', '--famille', 'x', '--projet', self.d)
        lance('note', '--portee', 'cet-agent', '--mots', 'b', '--corrige', 'facon', '--famille', 'y', '--projet', self.d)
        lance('range', 'C1', '--ou', 'T1', '--comme', 'regle', '--projet', self.d)
        self.assertEqual([c['id'] for c in boucle.a_ranger(self.d)], ['C2'])
        self.assertEqual(lance('range', 'C1', '--ou', 'T1', '--comme', 'regle', '--projet', self.d)[0], 2)

    def test_noter_et_ranger_d_un_coup(self):
        lance('note', '--portee', 'cet-agent', '--mots', 'autre', '--corrige', 'facon', '--famille', 'x', '--par', 'agent', '--projet', self.d)
        code, _ = lance('note', '--portee', 'cet-agent', '--mots', 'pas de sélecteur', '--corrige', 'sortie', '--famille', 'site', '--ou', 'atelier-ia PR 19', '--comme', 'fait', '--projet', self.d)
        self.assertEqual(code, 0)
        self.assertEqual([c['id'] for c in boucle.a_ranger(self.d)], ['C1'])
        self.assertEqual(boucle.a_ranger(self.d)[0]['par'], 'agent')
        self.assertEqual(lance('note', '--portee', 'cet-agent', '--mots', 'a', '--corrige', 'sortie', '--famille', 'x', '--ou', 'y', '--projet', self.d)[0], 2)

    def test_le_compte_par_famille(self):
        for _ in range(2):
            lance('note', '--portee', 'cet-agent', '--mots', 'a', '--corrige', 'sortie', '--famille', 'francais', '--projet', self.d)
        lance('range', 'C1', '--ou', 'x', '--comme', 'controle', '--projet', self.d)
        _, sortie = lance('compte', '--projet', self.d)
        self.assertIn('sortie | francais | 2 | 1', sortie)

    def test_le_debut_ne_casse_jamais(self):
        ancien = os.getcwd()
        os.chdir(self.d)
        try:
            self.assertEqual(lance('debut'), (0, ''))
            lance('note', '--portee', 'cet-agent', '--mots', 'a', '--corrige', 'sortie', '--famille', 'x', '--projet', self.d)
            code, sortie = lance('debut')
            self.assertEqual(code, 0)
            self.assertIn('1 correction(s)', sortie)
            self.assertIn('compte de la semaine', sortie)
            lance('compte', '--projet', self.d)
            self.assertNotIn('compte de la semaine', lance('debut')[1])
        finally:
            os.chdir(ancien)
if __name__ == '__main__':
    unittest.main()

class GardePage(unittest.TestCase):
    """"""

    def garde(self, appel):
        import json
        out = io.StringIO()
        with redirect_stdout(out):
            boucle.cmd_garde_page(None, io.StringIO(json.dumps(appel)))
        return out.getvalue()

    def test_une_page_de_lecture_a_part_est_refusee(self):
        sortie = self.garde({'tool_name': 'Artifact', 'tool_input': {'file_path': '/x/lecture-une app de recettes-1.html', 'title': 'Lecture une app de recettes, tour 1'}})
        self.assertIn('"deny"', sortie)
        self.assertIn('page commune', sortie)

    def test_une_page_de_traces_est_refusee(self):
        self.assertIn('"deny"', self.garde({'tool_name': 'Artifact', 'tool_input': {'file_path': '/x/traces-agent.html'}}))

    def test_une_autre_page_passe(self):
        self.assertEqual(self.garde({'tool_name': 'Artifact', 'tool_input': {'file_path': '/x/carrousel-evals.html'}}), '')

    def test_lire_un_artifact_passe(self):
        self.assertEqual(self.garde({'tool_name': 'Artifact', 'tool_input': {'action': 'read', 'url': 'https://claude.ai/artifact/lecture'}}), '')

    def test_un_appel_illisible_ne_bloque_rien(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = boucle.cmd_garde_page(None, io.StringIO('pas du json'))
        self.assertEqual((code, out.getvalue()), (0, ''))

class Traces(unittest.TestCase):
    """"""

    def setUp(self):
        self.racine = tempfile.mkdtemp()
        self.atelier = os.path.join(self.racine, 'atelier-ia')
        os.makedirs(os.path.join(self.atelier, 'veille', 'agents'))
        os.makedirs(os.path.join(self.racine, 'projet', 'journal'))

    def fiche(self, nom, traces):
        with open(os.path.join(self.atelier, 'veille', 'agents', nom), 'w', encoding='utf-8') as o:
            o.write(f'---\nnom: "la testeuse · script vidéo"\nlieu: "agent de conversation"\n{traces}\n---\n# x\n')

    def traces(self):
        return lance('traces', '--atelier', self.atelier, '--racine', self.racine)

    def test_un_agent_sans_lien_est_nomme(self):
        self.fiche('a.md', 'traces: ""')
        code, sortie = self.traces()
        self.assertEqual(code, 1)
        self.assertIn('a.md', sortie)

    def test_un_lien_sans_essai_est_nomme(self):
        self.fiche('a.md', 'traces: "/traces/a/projet/testeuse-script/"')
        code, sortie = self.traces()
        self.assertEqual(code, 1)
        self.assertIn('boucle cas --agent testeuse-script', sortie)

    def test_un_essai_mis_par_boucle_cas_branche_l_agent(self):
        self.fiche('a.md', 'traces: "/traces/a/projet/testeuse-script/"')
        projet = os.path.join(self.racine, 'projet')
        code, sortie = lance('cas', '--agent', 'testeuse-script', '--cas', 'nouilles', '--entree', 'la vidéo', '--sortie', 'le script', '--verdict', 'pass', '--note', 'juste', '--projet', projet, '--run', '{"service": "test"}')
        self.assertEqual(code, 0)
        self.assertIn('cas 1', sortie)
        self.assertEqual(lance('cas', '--agent', 'testeuse-script', '--cas', 'b', '--entree', 'e', '--sortie', 's', '--projet', projet, '--sans-run', 'à la main')[1].split()[1], '2')
        self.assertEqual(self.traces()[0], 0)

    def test_un_media_introuvable_est_nomme(self):
        """"""
        self.fiche('a.md', 'traces: "/traces/a/projet/testeuse-script/"')
        projet = os.path.join(self.racine, 'projet')
        with open(os.path.join(projet, 'photo.jpg'), 'wb') as o:
            o.write(b'x')
        lance('cas', '--agent', 'testeuse-script', '--cas', 'a', '--entree', 'e', '--sortie', 's', '--media', os.path.join(projet, 'photo.jpg'), '--projet', projet, '--run', '{"service": "test"}')
        self.assertEqual(self.traces()[0], 0)
        os.remove(os.path.join(projet, 'photo.jpg'))
        code, sortie = self.traces()
        self.assertEqual(code, 1)
        self.assertIn('cas 1 : photo.jpg', sortie)

    def test_le_gabarit_et_les_pages_sans_lieu_passent(self):
        self.fiche('_gabarit.md', 'traces: ""')
        with open(os.path.join(self.atelier, 'veille', 'agents', 'index.md'), 'w') as o:
            o.write('# Agents\n')
        self.assertEqual(self.traces()[0], 0)

    def test_le_debut_le_dit(self):
        self.fiche('a.md', 'traces: ""')
        os.environ['ATELIER_IA'] = self.atelier
        try:
            self.assertIn('sans traces', lance('debut')[1])
        finally:
            del os.environ['ATELIER_IA']

class Portee(unittest.TestCase):
    """"""

    def setUp(self):
        self.d = tempfile.mkdtemp()

    def note(self, portee, *rest):
        return lance('note', '--mots', 'pas de traces', '--corrige', 'facon', '--portee', portee, '--famille', 'x', '--projet', self.d, *rest)

    def test_la_portee_est_obligatoire(self):
        with self.assertRaises(SystemExit):
            lance('note', '--mots', 'a', '--corrige', 'sortie', '--famille', 'x', '--projet', self.d)

    def test_le_kit_refuse_une_place_hors_du_kit(self):
        self.note('le-kit')
        code, sortie = lance('range', '--ou', 'contenu outils/essai_voix.py', '--comme', 'controle', '--projet', self.d)
        self.assertEqual(code, 2)
        self.assertIn('du kit', sortie)
        self.assertEqual(lance('a-ranger', '--projet', self.d)[0], 1)

    def test_le_kit_se_range_dans_le_plugin(self):
        self.note('le-kit')
        code, _ = lance('range', '--ou', 'plugin agent-loop : boucle traces', '--comme', 'controle', '--projet', self.d)
        self.assertEqual(code, 0)

    def test_noter_et_ranger_hors_kit_d_un_coup_n_ecrit_rien(self):
        code, _ = self.note('le-kit', '--ou', 'contenu/outil.py', '--comme', 'controle')
        self.assertEqual(code, 2)
        self.assertEqual(lance('a-ranger', '--projet', self.d), (0, 'Rien à ranger.\n'))

    def test_cet_agent_se_range_dans_le_projet(self):
        self.note('cet-agent')
        self.assertEqual(lance('range', '--ou', 'contenu/outil.py', '--comme', 'controle', '--projet', self.d)[0], 0)

class TraceEnAttente(Traces):

    def test_un_agent_qui_attend_ses_entrees_n_est_pas_refuse(self):
        with open(os.path.join(self.atelier, 'veille', 'agents', 'm.md'), 'w', encoding='utf-8') as o:
            o.write('---\nlieu: "agent de conversation"\nblocs: "fiche=à la main; trace=pas encore"\ntraces: "/traces/a/projet/montage/"\n---\n')
        code, sortie = self.traces()
        self.assertEqual(code, 0)
        self.assertIn("pas encore d'essai", sortie)

class CasMedia(unittest.TestCase):
    """"""

    def setUp(self):
        self.d = os.path.realpath(tempfile.mkdtemp())
        os.makedirs(os.path.join(self.d, 'essai'))
        self.video = os.path.join(self.d, 'essai', 'video.mp4')
        open(self.video, 'wb').write(b'x')

    def lignes(self):
        import json
        return [json.loads(l) for l in open(os.path.join(self.d, 'journal', 'cas.jsonl'), encoding='utf-8')]

    def test_la_video_se_garde_relative_au_projet(self):
        code, _ = lance('cas', '--agent', 'montage', '--cas', 'Lasagnes', '--entree', 'rushes', '--sortie', 'Vidéo : essai/video.mp4', '--media', self.video, '--projet', self.d, '--sans-run', 'test')
        self.assertEqual(code, 0)
        self.assertEqual(self.lignes()[0]['medias'], ['essai/video.mp4'])

    def test_une_sortie_qui_nomme_une_video_sans_media_est_refusee(self):
        code, _ = lance('cas', '--agent', 'montage', '--cas', 'Lasagnes', '--entree', 'rushes', '--sortie', 'Vidéo : essai/video.mp4, 46 plans', '--projet', self.d)
        self.assertEqual(code, 2)
        self.assertFalse(os.path.exists(os.path.join(self.d, 'journal', 'cas.jsonl')))

    def test_media_entree_garde_les_fichiers_recus_et_le_dit(self):
        """Round 2 : les rushes d'un montage sont reçus par l'agent ; la page les montre dans l'entrée."""
        autre = os.path.join(self.d, 'essai', 'IMG_1.MOV')
        open(autre, 'wb').write(b'y')
        code, _ = lance('cas', '--agent', 'rushes', '--cas', 'L', '--entree', 'rushes', '--sortie', '1. couper [IMG_1, 0:00-0:04]', '--media-entree', self.video, '--media-entree', autre, '--projet', self.d, '--sans-run', 'test')
        self.assertEqual(code, 0)
        ligne = self.lignes()[0]
        self.assertEqual((ligne['medias'], ligne['medias_en']), (['essai/video.mp4', 'essai/IMG_1.MOV'], 'entree'))

    def test_media_entree_introuvable_ou_avec_media_est_refuse(self):
        code, _ = lance('cas', '--agent', 'rushes', '--cas', 'L', '--entree', 'e', '--sortie', 's', '--media-entree', os.path.join(self.d, 'essai', 'absent.MOV'), '--projet', self.d, '--sans-run', 'test')
        self.assertEqual(code, 2)
        code, _ = lance('cas', '--agent', 'rushes', '--cas', 'L', '--entree', 'e', '--sortie', 's', '--media', self.video, '--media-entree', self.video, '--projet', self.d, '--sans-run', 'test')
        self.assertEqual(code, 2)
        self.assertFalse(os.path.exists(os.path.join(self.d, 'journal', 'cas.jsonl')))

    def test_decision_est_gardee_telle_quelle(self):
        """T1 : la file du téléphone compare la décision, pas le texte ; boucle cas la pose."""
        code, _ = lance('cas', '--agent', 'photo', '--cas', 'L', '--entree', 'e', '--sortie', 'montrée, des cookies', '--decision', '{"publique": true, "nourriture": true, "personne": false, "choquant": false}', '--projet', self.d, '--sans-run', 'test')
        self.assertEqual(code, 0)
        self.assertEqual(self.lignes()[0]['decision'], {'publique': True, 'nourriture': True, 'personne': False, 'choquant': False})

    def test_decision_illisible_ou_vide_est_refusee(self):
        for mauvaise in ('pas du json', '{}', '3'):
            code, _ = lance('cas', '--agent', 'photo', '--cas', 'L', '--entree', 'e', '--sortie', 's', '--decision', mauvaise, '--projet', self.d, '--sans-run', 'test')
            self.assertEqual(code, 2, mauvaise)
        self.assertFalse(os.path.exists(os.path.join(self.d, 'journal', 'cas.jsonl')))

    def test_un_cas_sans_media_entree_n_a_pas_de_medias_en(self):
        code, _ = lance('cas', '--agent', 'montage', '--cas', 'L', '--entree', 'e', '--sortie', 's', '--media', self.video, '--projet', self.d, '--sans-run', 'test')
        self.assertEqual(code, 0)
        self.assertNotIn('medias_en', self.lignes()[0])

    def test_un_media_hors_du_projet_est_refuse(self):
        dehors = tempfile.mktemp(suffix='.mp4')
        open(dehors, 'wb').write(b'x')
        code, _ = lance('cas', '--agent', 'montage', '--cas', 'L', '--entree', 'e', '--sortie', 's', '--media', dehors, '--projet', self.d)
        self.assertEqual(code, 2)

    def test_les_zones_du_cas_s_ecrivent_dans_la_ligne(self):
        """"""
        consigne = os.path.join(self.d, 'consigne.md')
        open(consigne, 'w', encoding='utf-8').write('Tu es un cuisinier.\n')
        code, _ = lance('cas', '--agent', 'montage', '--cas', 'Z', '--entree', 'rushes', '--sortie', '++nouveau++ ~~vieux~~', '--a-regarder', 'le ton', '--attendu', 'court', '--consigne', '@' + consigne, '--consigne-version', 'v3', '--projet', self.d, '--sans-run', 'test')
        self.assertEqual(code, 0)
        ligne = self.lignes()[0]
        self.assertEqual((ligne['a_regarder'], ligne['attendu']), ('le ton', 'court'))
        self.assertEqual(ligne['consigne'], {'version': 'v3', 'texte': 'Tu es un cuisinier.'})
        self.assertEqual(ligne['entree'], 'rushes')

    def test_un_cas_sans_les_zones_reste_comme_avant(self):
        code, _ = lance('cas', '--agent', 'montage', '--cas', 'Z', '--entree', 'e', '--sortie', 's', '--projet', self.d, '--sans-run', 'test')
        self.assertEqual(code, 0)
        ligne = self.lignes()[0]
        for cle in ('a_regarder', 'attendu', 'consigne'):
            self.assertNotIn(cle, ligne)

    def test_une_version_de_consigne_sans_consigne_est_refusee(self):
        code, _ = lance('cas', '--agent', 'montage', '--cas', 'Z', '--entree', 'e', '--sortie', 's', '--consigne-version', 'v3', '--projet', self.d, '--sans-run', 'test')
        self.assertEqual(code, 2)
        self.assertFalse(os.path.exists(os.path.join(self.d, 'journal', 'cas.jsonl')))

    def test_l_aide_de_cas_nomme_les_zones(self):
        doc = boucle.__doc__
        for mot in ('--a-regarder', '--attendu', '--consigne-version', '++texte++', '~~texte~~'):
            self.assertIn(mot, doc)

class Run(unittest.TestCase):
    """"""

    def test_un_journal_de_sous_agent_donne_modele_jetons_duree_cout(self):
        import json
        d = tempfile.mkdtemp()
        j = os.path.join(d, 'agent-x.jsonl')
        u = {'input_tokens': 10, 'output_tokens': 1000, 'cache_read_input_tokens': 100000, 'cache_creation': {'ephemeral_5m_input_tokens': 20000, 'ephemeral_1h_input_tokens': 0}}
        with open(j, 'w') as f:
            for s, mid in (('2026-12-12T19:00:00Z', 'a'), ('2026-12-12T19:00:01Z', 'a'), ('2026-12-12T19:01:40Z', 'b')):
                f.write(json.dumps({'type': 'assistant', 'timestamp': s, 'message': {'id': mid, 'model': 'claude-sonnet-5-5', 'usage': u, 'content': [{'type': 'tool_use'}]}}) + '\n')
        json.dump({'description': 'plans', 'effort': 'high'}, open(os.path.join(d, 'agent-x.meta.json'), 'w'))
        r = boucle.run_de(j)
        self.assertEqual((r['modele'], r['effort'], r['appels'], r['outils'], r['duree_s']), ('claude-sonnet-5-5', 'high', 2, 3, 100.0))
        self.assertEqual(r['jetons']['sortie'], 2000)
        self.assertAlmostEqual(r['cout_usd'], 2 * (10 * 2 + 1000 * 10 + 100000 * 0.1 + 20000 * 2 * 1.25) / 1000000.0, places=4)

    def setUp(self):
        self.d = os.path.realpath(tempfile.mkdtemp())

    def lignes(self):
        import json
        return [json.loads(l) for l in open(os.path.join(self.d, 'journal', 'cas.jsonl'), encoding='utf-8')]

    def test_un_cas_sans_ses_runs_est_refuse(self):
        """"""
        code, _ = lance('cas', '--agent', 'montage', '--cas', 'L', '--entree', 'e', '--sortie', 's', '--projet', self.d)
        self.assertEqual(code, 2)
        self.assertFalse(os.path.exists(os.path.join(self.d, 'journal', 'cas.jsonl')))

    def test_run_dernier_prend_le_sous_agent_le_plus_recent(self):
        import json, time
        j = os.path.join(self.d, 'journaux')
        for nom, quand in (('vieux', 1000), ('neuf', 2000)):
            dossier = os.path.join(j, 'p', 's', 'subagents')
            os.makedirs(dossier, exist_ok=True)
            f = os.path.join(dossier, f'agent-{nom}.jsonl')
            open(f, 'w').write(json.dumps({'type': 'assistant', 'timestamp': '2026-12-12T19:00:00Z', 'message': {'id': nom, 'model': 'claude-sonnet-5-5', 'usage': {'output_tokens': 1}, 'content': []}}) + '\n')
            json.dump({'description': nom}, open(f[:-6] + '.meta.json', 'w'))
            os.utime(f, (quand, quand))
        os.environ['BOUCLE_JOURNAUX'] = j
        try:
            code, _ = lance('cas', '--agent', 'm', '--cas', 'L', '--entree', 'e', '--sortie', 's', '--run', 'dernier', '--projet', self.d)
        finally:
            del os.environ['BOUCLE_JOURNAUX']
        self.assertEqual(code, 0)
        self.assertEqual(self.lignes()[0]['runs'][0]['quoi'], 'neuf')

    def test_un_cas_sans_run_est_marque_hors_agent(self):
        """"""
        code, _ = lance('cas', '--agent', 'm', '--cas', 'L', '--entree', 'e', '--sortie', 's', '--sans-run', 'à la main', '--projet', self.d)
        self.assertEqual(code, 0)
        d = self.lignes()[0]
        self.assertEqual((d['cas'], d['retouche']['ou']), ('⚠ hors agent · L', 'sortie'))
