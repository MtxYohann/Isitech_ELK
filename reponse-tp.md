# TP 1 Initialisation Docker + advenced infos

## Exercice 4.1.1
L'ip du network :
``` bash
docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' es01
172.18.0.2 
```

## Exercice 4.1.2

``` bash
docker inspect -f '{{.State.Health.Status}}' es01
healthy 
```

## Exercice 4.2.1

```bash
ocker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}'
CONTAINER ID   NAME      CPU %     MEM USAGE / LIMIT    MEM %     NET I/O           BLOCK I/O         PIDS
7e3dd54220da   es01      7.50%     1.303GiB / 7.75GiB   16.81%    39.9MB / 10.9MB   7.36MB / 87.6MB   187
```

On voit MEM USAGE 1,303Go / 7,75Go

## Exercice 4.2.2

Le CPU est a environ 7,50%, le pourcentage vari car il l'examine en temps réel

## Exercice 4.3.1 

```bash
find /usr/share/elasticsearch/data/ -name "*.dat"
```
La commande si dessus ne retourne rien, il n'y a donc pas de fichier `.dat` dans `/data`

## Exercice 4.4.1

Le chemin système du volume `es-data`

```bash
"Mountpoint": "/var/lib/docker/volumes/elk_esdata01/_data"
```

## Exercice 4.5.1

Le subnet du network elk_elastic :

```bash
"Subnets": {
                "172.18.0.0/16": {
                    "IPsInUse": 5,
                    "DynamicIPsAvailable": 65531
                }
            }
```

## Exercice 5.1.1

```bash
curl -X GET "localhost:9200/_cluster/health?level=indices&pretty"
```

Liste tous les index actif sur le cluster actuellement 41.

## Exercice 5.2.1

On voit avec la commande ```curl -X GET "localhost:9200/_cluster/stats?human&pretty"``` que le total_data_set_size est a ``3,1mb``

## Exercice 5.3.1 

le pourcentage de heap JVM utilisé ``79%``

## Exercice 5.3.2

Depuis le démarrage il y a eu 76 gc, on peut le voir avec la commande `curl -X GET "localhost:9200/_nodes/stats/jvm?pretty"`, dans "gc"

## Exercice 5.4.1

0 car on vient de créer

## Exercice 5.5.1

Il y a 0 tache en attente

```bash
curl -X GET "localhost:9200/_cat/pending_tasks?v"
```

## Exercice 6.4.1

L'intervale par defaut est de 1 Seconde


# TP 3 

## Exercice 4.1.1

Voici la nouvelle cammande ajoute une filtre range sur le prix dans le tableau filter en dessous de la géo_distance

```json
{
    "range": {
    "price": {
        "lt": 150
    }
    }
}
```

## Exercice 4.2.1

J'ai modifié les coordonnées de l'angle en haut à gauche et bas a droite pour recadrer le bounding box
```json
GET /airbnb-listings/_search
{
  "query": {
    "bool": {
      "filter": [
        {
          "geo_bounding_box": {
            "location": {
              "top_left": {
                "lat": 45.668885, 
                "lon": 4.530571
              },
              "bottom_right": {
                "lat": 45.596497,
                "lon": 4.701169
              }
            }
          }
        }
      ]
    }
  },
  "size": 20
}
```

## Exercice 4.4.1

```json
GET /airbnb-listings/_search
{
  "query": {
    "bool": {
      "filter": [
        {
          "geo_distance": {
            "distance": "5km",
            "location": {
              "lat": 40.7128,
              "lon": -74.0060
            }
          }
        },
        {
          "range": {
            "price": {
              "lt": 100
            }
          }
        },
        {
          "term": {
            "host.host_is_superhost": true
          }
        },
        {
          "term": {
            "instant_bookable": true
          }
        }
      ]
    }
  },
  "sort": [
    {
      "_geo_distance": {
        "location": {
          "lat": 48.8566,
          "lon": 2.3522
        },
        "order": "asc",
        "unit": "km"
      }
    },
    { "rating": "desc" }
  ],
  "size": 20
}
```

## Exercice 4.5.1

```json
GET /airbnb-listings/_search
{
  "query": {
    "nested": {
      "path": "reviews",
      "query": {
        "bool": {
          "must": [
            {
              "term": {
                "reviews.comment": "amazing"
              }
            },
            {
              "range": {
                "reviews.date": {
                  "gte": "2026-01-01",
                  "lte": "2026-12-31"
                }
              }
            }
          ]
        }
      },
      "inner_hits": {
        "size": 3,
        "_source": ["reviews.reviewer_name", "reviews.rating", "reviews.comment"]
      }
    }
  },
  "size": 10
}
```

## Exercice 5.1.1 

On pourrat visualisé plus tard avec `precision: 7` pour voir les détails au niveau des rues

## Exercice 5.3.1

il faut modifier la valeur que prend `avg_price`, *asc* pour le plus bas en premier et *desc* pour le plus haut.

```json
"terms": {
        "field": "address.neighborhood",
        "size": 20,
        "order": {
          "avg_price": "asc"
        }
      },
```

## Exercice 6.2.1

Pour augmenter le score si c'est un superhost il faut ajouter un script :

```json
GET /airbnb-listings/_search
{
  "query": {
    "function_score": {
      "query": {
        "match_all": {}
      },
      "script_score": {
        "script": {
          "source": """
            double score = _score;

            if (
              doc['host.host_is_superhost'].size() > 0 &&
              doc['host.host_is_superhost'].value
            ) {
              return score * 1.2;
            }

            return score;
          """
        }
      }
    }
  },
  "size": 10,
  "sort": [
    "_score"
  ]
}
```

# TP découverte

## Phase 1

### Exploration initiale


Pour commencer on vas analyser le fichier dataset.csv pour cela on fait la commande `wc -l dataset.csv` pour afficher le nombre de ligne.

#### Colonnes disponibles

Le dataset contient les colonnes suivantes :

Identifiants : 
- id
- spkid
- pdes

Informations nominales :
- full_name
- name
- prefix

Classification : 
- neo
- pha
- class

Caractéristiques physiques :
- H
- diameter
- albedo
- diameter_sigma

Paramètres orbitaux :
- e 
- a 
- q 
- i 
- om
- w
- ma
- ad
- n
- per
- per_y
- moid
- moid_ld

Informations temporelles :
- epoch
- epoch_mjd
- epoch_cal
- tp
- tp_cal

Mesures d'incertitude :

tous les champs commençant par sigma_

Qualité des données :
- rms

#### Types de données observés

Champs textuels :

- id
- full_name
- name
- prefix
- orbit_id
- class
- equinox

Champs numériques :

La majorité des colonnes sont numériques :

entiers : 

- spkid
- epoch_mjd

décimaux : 
- diameter
- albedo
- e
- a
- i
- per
- etc.

notation scientifique :
- sigma_e
- sigma_a
- sigma_i
- etc.

Champs booléens :
- neo
- pha 


#### Valeur manquante 

Pour observer les valeurs manquantes dans le `dataset.csv`on peut utiliser la commande 
```bash 
awk -F',' '{for(i=1;i<=NF;i++) if($i=="") c[i]++} END{for(i in c) print i,c[i]}' dataset.csv
```

Cette commande me retourne le résultat suivant
```
24 1
25 4
5 936460
6 958506
7 4
8 19921
29 4
9 6263
40 19926
41 19922
42 19922
43 19926
45 2
10 822315
11 823421
12 822443
30 1
31 19921
32 127
33 19922
34 19922
35 19922
36 19922
37 19922
38 19922
39 19922
```

Les valeurs représente :
````
colonne  ->  valeurs vides
colonne  ->  valeurs vides
colonne  ->  valeurs vides
````

Observation des données manquantes :

L'analyse des valeurs manquantes montre que certaines colonnes sont très bien renseignées tandis que d'autres présentent un nombre important d'absences.

Les champs d'identification et les principaux paramètres orbitaux sont presque entièrement renseignés, avec seulement quelques valeurs manquantes.

Le champ prefix est vide pour la grande majorité des astéroïdes.

Les caractéristiques physiques telles que diameter, albedo et diameter_sigma contiennent plus de 800 000 valeurs manquantes. Ces mesures ne sont donc disponibles que pour une partie des astéroïdes observés.

Les champs d'incertitude (sigma_*) présentent environ 20 000 valeurs manquantes, ce qui indique que certains objets ne disposent pas de mesures orbitales suffisamment précises.

Les indicateurs neo et pha sont globalement bien renseignés, avec très peu de valeurs absentes.


## Phase 2

### Analyse des types 

Grâce a notre exploration initiale du fichier on peut déterminer facilement les types de nos données :

id → keyword
spkid → long
pdes → keyword
full_name → text + keyword (multi-field)
name → text + keyword (multi-field)
prefix → keyword
neo → boolean
pha → boolean
class → keyword
H → float
diameter → float
albedo → float
diameter_sigma → float
e → float
a → float
q → float
i → float
om → float
w → float
ma → float
ad → float
n → float
epoch → double
epoch_mjd → integer
epoch_cal → date
tp → double
tp_cal → date
per → float
per_y → float
moid → float
moid_ld → float
sigma_e → float
sigma_a → float
sigma_q → float
sigma_i → float
sigma_om → float
sigma_w → float
sigma_ma → float
sigma_ad → float
sigma_n → float
sigma_tp → float
sigma_per → float
orbit_id → keyword
equinox → keyword
rms → float

### Définition du mapping

Pour le mapping j'ai choisi le mode  `Dynamic : strict` pour contrôler les introductions de champs au moment de l'indexation.


```json
PUT /asteroids
{
  "settings": {
    "number_of_shards": 1,
    "number_of_replicas": 0
  },
  "mappings": {
    "dynamic": "strict",
    "properties": {

      "id": {
        "type": "keyword"
      },
      "spkid": {
        "type": "long"
      },
      "pdes": {
        "type": "keyword"
      },

      "full_name": {
        "type": "text",
        "fields": {
          "keyword": {
            "type": "keyword"
          }
        }
      },
      "name": {
        "type": "text",
        "fields": {
          "keyword": {
            "type": "keyword"
          }
        }
      },
      "prefix": {
        "type": "keyword"
      },

      "neo": {
        "type": "boolean"
      },
      "pha": {
        "type": "boolean"
      },
      "class": {
        "type": "keyword"
      },

      "H": {
        "type": "float"
      },
      "diameter": {
        "type": "float"
      },
      "albedo": {
        "type": "float"
      },
      "diameter_sigma": {
        "type": "float"
      },

      "orbit_id": {
        "type": "keyword"
      },
      "equinox": {
        "type": "keyword"
      },

      "e": { "type": "float" },
      "a": { "type": "float" },
      "q": { "type": "float" },
      "i": { "type": "float" },
      "om": { "type": "float" },
      "w": { "type": "float" },
      "ma": { "type": "float" },
      "ad": { "type": "float" },
      "n": { "type": "float" },

      "epoch": { "type": "double" },
      "epoch_mjd": { "type": "integer" },
      "epoch_cal": { "type": "date" },

      "tp": { "type": "double" },
      "tp_cal": { "type": "date" },

      "per": { "type": "float" },
      "per_y": { "type": "float" },

      "moid": { "type": "float" },
      "moid_ld": { "type": "float" },

      "rms": { "type": "float" },

      "sigma_e": { "type": "float" },
      "sigma_a": { "type": "float" },
      "sigma_q": { "type": "float" },
      "sigma_i": { "type": "float" },
      "sigma_om": { "type": "float" },
      "sigma_w": { "type": "float" },
      "sigma_ma": { "type": "float" },
      "sigma_ad": { "type": "float" },
      "sigma_n": { "type": "float" },
      "sigma_tp": { "type": "float" },
      "sigma_per": { "type": "float" }
    }
  }
}
```

## Phase 3

### Préparation des données

Pour transformé les données je créer un script python `transform.py` 

il faut ensuite executer le script avec la commande `python3 transform.py`.

Ce script permet le formatage des booléens (Y/N vers true/false), la gestion des valeurs vides (maintenant à null), conversion des types numériques et est au format d'entrée pour l'API Bulk (ndjson)


### Stratégie d'indexation

Pour notre stratégie voici les settings avant d'indexer :
```json
PUT /asteroids/_settings
{
  "index": {
    "number_of_replicas": 0,
    "refresh_interval": "-1",
    "translog.durability": "async"
  }
}
```

Le nombre de réplicas est à 0, pour ne pas faire de doublon pendant l'ingestion des données se qui la rend plus rapide.
On désactive le refresh automatique. Cela vas éviter de recréer l'index toute les secondes, donc enorme gain de perf (penser à le remettre après)

On met le translog en async pour réduire les écritures disque, se qui vas améliorer la vitesse d'ingestion.


### 3.3 Vérification

Une fois l'indexation terminée, on vérifie que tout s'est bien passé.

#### Nombre de documents indexés

```bash
GET /asteroids/_count
```

Résultat obtenu :
```json
{
  "count": 958524,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  }
}
```

#### Taille de l'index sur disque

```bash
GET /_cat/indices/asteroids?v&h=index,docs.count,store.size,pri.store.size
```

Résultat :
```
index     docs.count store.size pri.store.size
asteroids     958524    702.6mb        702.6mb
```

#### Structure d'un document (échantillon)

```bash
GET /asteroids/_search
{
  "size": 1
}
```

Résultat :
```json
{
        "_index": "asteroids",
        "_id": "NwTm1Z4BdHvgAyb9aCt4",
        "_score": 1,
        "_source": {
          "id": "a0000001",
          "spkid": 2000001,
          "full_name": "1 Ceres",
          "pdes": "1",
          "name": "Ceres",
          "prefix": null,
          "neo": false,
          "pha": false,
          "H": 3.4,
          "diameter": 939.4,
          "albedo": 0.09,
          "diameter_sigma": 0.2,
          "orbit_id": "JPL 47",
          "epoch": 2458600.5,
          "epoch_mjd": 58600,
          "epoch_cal": "2019-04-27",
          "equinox": "J2000",
          "e": 0.0760090265983052,
          "a": 2.769165148633284,
          "q": 2.558683601195717,
          "i": 10.59406719506626,
          "om": 80.30553090445737,
          "w": 73.59769469844186,
          "ma": 77.37209751948711,
          "ad": 2.979646696070851,
          "n": 0.2138852265918273,
          "tp": 2458238.754129318,
          "tp_cal": "2018-04-30",
          "per": 1683.145702657688,
          "per_y": 4.60820178687936,
          "moid": 1.59478,
          "moid_ld": 620.6405326,
          "sigma_e": 4.819e-12,
          "sigma_a": 1.0328e-11,
          "sigma_q": 1.9569e-11,
          "sigma_i": 4.6089e-9,
          "sigma_om": 6.1688e-8,
          "sigma_w": 6.6248e-8,
          "sigma_ma": 7.8207e-9,
          "sigma_ad": 1.1113e-11,
          "sigma_n": 1.1965e-12,
          "sigma_tp": 3.7829e-8,
          "sigma_per": 9.4159e-9,
          "class": "MBA",
          "rms": 0.43301
        }
}
```

On constate que les booléens sont bien en `true`/`false`, les valeurs vides en `null`, et les dates au format `YYYY-MM-DD`.

#### Remise en place des settings post-indexation

```json
PUT /asteroids/_settings
{
  "index": {
    "refresh_interval": "1s"
  }
}
```

---

## Phase 4 : Requêtes de découverte

### 4.1 Requêtes simples

#### Retrouver un astéroïde par son nom exact

```json
GET /asteroids/_search
{
  "query": {
    "term": {
      "full_name.keyword": "1 Ceres"
    }
  }
}
```

#### Lister les astéroïdes Near-Earth Objects

```json
GET /asteroids/_search
{
  "query": {
    "term": {
      "neo": true
    }
  },
  "size": 10
}
```

#### Filtrer les astéroïdes potentiellement dangereux

```json
GET /asteroids/_search
{
  "query": {
    "bool": {
      "filter": [
        { "term": { "pha": true } }
      ]
    }
  },
  "size": 10
}
```

#### Chercher les astéroïdes d'une classe spécifique

```json
GET /asteroids/_search
{
  "query": {
    "term": {
      "class": "MBA"
    }
  },
  "size": 10
}
```

---

### 4.2 Requêtes numériques

#### Astéroïdes de plus de 100 km de diamètre

```json
GET /asteroids/_search
{
  "query": {
    "range": {
      "diameter": {
        "gte": 100
      }
    }
  },
  "sort": [{ "diameter": "desc" }],
  "size": 10
}
```

#### Astéroïdes avec une albedo élevée (surface très réfléchissante)

On considère une albedo supérieure à 0.3 comme élevée.

```json
GET /asteroids/_search
{
  "query": {
    "range": {
      "albedo": {
        "gte": 0.3
      }
    }
  },
  "size": 10
}
```

#### Combinaison de critères : gros astéroïde ET potentiellement dangereux

```json
GET /asteroids/_search
{
  "query": {
    "bool": {
      "filter": [
        { "term":  { "pha": true } },
        { "range": { "diameter": { "gte": 1 } } }
      ]
    }
  },
  "sort": [{ "diameter": "desc" }],
  "size": 10
}
```

---

### 4.3 Agrégations statistiques

#### Distribution des classes d'astéroïdes

```json
GET /asteroids/_search
{
  "size": 0,
  "aggs": {
    "par_classe": {
      "terms": {
        "field": "class",
        "size": 20
      }
    }
  }
}
```

Résultat (extrait) :
```json
{
          "key": "MBA",
          "doc_count": 855954
        },
        {
          "key": "OMB",
          "doc_count": 28355
        },
        {
          "key": "IMB",
          "doc_count": 20360
        },
        {
          "key": "MCA",
          "doc_count": 18685
        },
        {
          "key": "APO",
          "doc_count": 12687
        },
        {
          "key": "AMO",
          "doc_count": 8457
        },
        {
          "key": "TJN",
          "doc_count": 8221
        },
        {
          "key": "TNO",
          "doc_count": 3468
        },
        {
          "key": "ATE",
          "doc_count": 1729
        },
        {
          "key": "CEN",
          "doc_count": 506
        },
        {
          "key": "AST",
          "doc_count": 76
        },
        {
          "key": "IEO",
          "doc_count": 22
        },
        {
          "key": "HYA",
          "doc_count": 4
        }
```


#### Statistiques sur les diamètres

```json
GET /asteroids/_search
{
  "size": 0,
  "aggs": {
    "stats_diametre": {
      "extended_stats": {
        "field": "diameter"
      }
    },
    "percentiles_diametre": {
      "percentiles": {
        "field": "diameter",
        "percents": [25, 50, 75, 95, 99]
      }
    }
  }
}
```

#### Proportion de NEO et PHA

```json
GET /asteroids/_search
{
  "size": 0,
  "aggs": {
    "repartition_neo": {
      "terms": { "field": "neo" }
    },
    "repartition_pha": {
      "terms": { "field": "pha" }
    }
  }
}
```
#### Corélation entre diamètre et magnitude

```json
GET /asteroids/_search
{
  "size": 1000,
  "_source": ["H", "diameter"],
  "query": {
    "bool": {
      "filter": [
        { "exists": { "field": "H" } },
        { "exists": { "field": "diameter" } }
      ]
    }
  }
}
```

#### Top 10 des plus gros astéroïdes

```json
GET /asteroids/_search
{
  "size": 10,
  "_source": ["full_name", "diameter", "class", "neo", "pha"],
  "query": {
    "exists": { "field": "diameter" }
  },
  "sort": [{ "diameter": "desc" }]
}
```

---

### 4.4 Requêtes avancées

#### Astéroïdes PHA de plus de 1 km avec distribution par classe


```json
GET /asteroids/_search
{
  "size": 0,
  "query": {
    "bool": {
      "filter": [
        { "term":  { "pha": true } },
        { "range": { "diameter": { "gte": 1 } } }
      ]
    }
  },
  "aggs": {
    "par_classe": {
      "terms": {
        "field": "class",
        "size": 20
      },
      "aggs": {
        "diametre_moyen": {
          "avg": { "field": "diameter" }
        },
        "diametre_max": {
          "max": { "field": "diameter" }
        }
      }
    }
  }
}
```

#### Corrélation albedo par classe

```json
GET /asteroids/_search
{
  "size": 0,
  "aggs": {
    "par_classe": {
      "terms": {
        "field": "class",
        "size": 20
      },
      "aggs": {
        "albedo_stats": {
          "stats": { "field": "albedo" }
        }
      }
    }
  }
}
```

#### Comparaison statistique NEO vs non-NEO

```json
GET /asteroids/_search
{
  "size": 0,
  "aggs": {
    "neo_vs_non_neo": {
      "terms": { "field": "neo" },
      "aggs": {
        "stats_diametre": {
          "stats": { "field": "diameter" }
        },
        "stats_magnitude": {
          "stats": { "field": "H" }
        }
      }
    }
  }
}
```

#### Recherche par pattern de nom


```json
GET /asteroids/_search
{
  "query": {
    "bool": {
      "should": [
        { "match": { "full_name": "Apollo" } },
        { "wildcard": { "full_name.keyword": "*Apollo*" } }
      ]
    }
  },
  "size": 10
}
```


## Phase 5 : Visualisations

### 5.1 

Vues de données bien créer via `http://localhost:5601/app/management/kibana/dataViews#/`



### 5.2

Ce visuel rcorrespond a une aggregation sur les class.


![](img/agg_class.png)


Ce visuel permet de voir le nombre d'astéroides dangereux grâce à un filtre (on le voit en haut a gauche de l'image)

![](img/pha_filtre.png)


### 5.3

Ce visuel permet de gauger le poucentage d'astéroides dangereux grâce à une formule.


![](img/pha_formule.png)

### 5.4

![](img/tableau.png)


## Phase 6 : Analyse et optimisation

### 6.1

La Profile API permet d'observer le détail de l'exécution d'une requête et d'identifier les opérations les plus coûteuses. Sur les requêtes simples utilisant des champs booléens (pha), les temps d'exécution observés sont très faibles.

```json
GET asteroids/_search
{
  "profile": true,
  "query": {
    "term": {
      "pha": true
    }
  }
}
```

Pour la partie slow log on peut voir nos settings actuel avec `GET asteroids/_settings` et les changer avec par exemple :

```json 
PUT /asteroids/_settings
{
  "index.search.slowlog.threshold.query.warn": "1s",
  "index.search.slowlog.threshold.query.info": "500ms",
  "index.search.slowlog.threshold.query.debug": "200ms",
  "index.search.slowlog.threshold.fetch.warn": "1s"
}
```

Exemple de requêtes lente :

````json
GET /asteroids/_search
{
  "query": {
    "match_all": {}
  },
  "size": 10000
}
````

Les requêtes les plus lentes sont généralement celles de type `Aggregations`

Pour le mapping après utilisation je ne trouve pas qu'il y ait besoin de changer des types.

Les aggregations sont-elles optimales ?

Oui, car elles s'appuient principalement sur :

- keyword
- boolean
- numeric

### 6.2

Un forcemerge a été exécuté afin de fusionner les segments Lucene après l'indexation. Cette opération est pertinente pour un index principalement utilisé en lecture.

`POST asteroids/_forcemerge?max_num_segments=1`


Un alias asteroids_current a été créé pour découpler les applications du nom réel de l'index. Cette méthode facilite les opérations de réindexation et les évolutions futures sans modifier les requêtes existantes.

```json
POST _aliases
{
  "actions": [
    {
      "add": {
        "index": "asteroids",
        "alias": "asteroids_current"
      }
    }
  ]
}
```

### 6.3

Cas d'usage Système d'alerte pour nouveaux asteroides potentiellement dangereux.

Pour ce cas les requêtes les plus fréquentes seraient :

Détection des astéroides dangereux

```json
GET asteroids/_search
{
  "query": {
    "term": {
      "pha": true
    }
  }
}
```

Détection des astéroides proche de la Terre

```json
GET asteroids/_search
{
  "query": {
    "term": {
      "neo": true
    }
  }
}
```

Pour la partie monitoring vas utiliser pratiquement les mêmes requêtes mais avec la méthode `_count`

```json
GET asteroids/_count
{
  "query": {
    "term": {
      "neo": true
    }
  }
}
```


```json
GET asteroids/_count
{
  "query": {
    "term": {
      "neo": true
    }
  }
}
```

Optimisation effectué :

Mapping adapter au requêtes et au données 

```json
"pha": { "type": "boolean" }
"neo": { "type": "boolean" }
```

Permet le filtrage et pas de calcule de score 

Le force merge `POST asteroids/_forcemerge?max_num_segments=1`

On met aussi en place un alias pour pouvoir indexer sans casser le système d'alerte.

`asteroids_current`


Les garanties de performence necessaires

Dans notre cas d'un système d'alerte il faut une latence très faible (boolean très bien dans ce cas).
Une disponibilité continue et une capacité à traiter un volume important de données.

