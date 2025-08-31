# export_pdf.py - relatórios PDF (jogador e adversário)
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
import io
import pandas as pd

def _table(df: pd.DataFrame, title: str):
    data = [list(df.columns)] + df.values.tolist()
    t = Table(data, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0), colors.HexColor('#6FFFE9')),
        ('TEXTCOLOR',(0,0),(-1,0), colors.HexColor('#0b0b12')),
        ('ALIGN',(0,0),(-1,-1),'CENTER'),
        ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),
        ('FONTSIZE',(0,0),(-1,0),10),
        ('BOTTOMPADDING',(0,0),(-1,0),6),
        ('GRID',(0,0),(-1,-1),0.25, colors.grey),
        ('ROWBACKGROUNDS',(0,1),(-1,-1), [colors.whitesmoke, colors.HexColor('#eef9ff')]),
    ]))
    story = [Paragraph(f"<b>{title}</b>", getSampleStyleSheet()['Heading3']), Spacer(1,6), t]
    return story

def build_player_pdf(player_name: str, evol_df: pd.DataFrame, agg_row: pd.Series) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=1.5*cm, rightMargin=1.5*cm, topMargin=1.2*cm, bottomMargin=1.2*cm)
    styles = getSampleStyleSheet()
    story = []
    story.append(Paragraph(f"<para align='center'><font size=16><b>Relatório — {player_name}</b></font></para>", styles['Normal']))
    story.append(Spacer(1,12))
    stats = pd.DataFrame([{
        "Partidas": int(agg_row.get("Partidas",0)),
        "Gols": int(agg_row.get("Gols",0)),
        "Assistências": int(agg_row.get("Assistencias",0)),
        "Nota média": round(float(agg_row.get("Nota_media",0.0)), 2),
        "Precisão passe (%)": round(float(agg_row.get("Precisao_passe",0.0)), 1),
        "Taxa drible (%)": round(float(agg_row.get("Taxa_drible",0.0)), 1),
    }])
    story += _table(stats, "KPIs")
    story.append(Spacer(1,12))
    e = evol_df.copy()
    if 'Data' in e.columns:
        e = e.sort_values('Data')
    e['Precisao_passe'] = (e['Precisao_passe']*100).round(1) if e['Precisao_passe'].max()<=1.5 else e['Precisao_passe'].round(1)
    e['Taxa_drible'] = (e['Taxa_drible']*100).round(1) if e['Taxa_drible'].max()<=1.5 else e['Taxa_drible'].round(1)
    cols = [c for c in ["Data","Nota","Gols","Assistencias","Precisao_passe","Taxa_drible"] if c in e.columns]
    story += _table(e[cols].fillna(""), "Evolução por partida")
    doc.build(story)
    return buf.getvalue()

def build_club_pdf(club: str, agg_df: pd.DataFrame) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=1.5*cm, rightMargin=1.5*cm, topMargin=1.2*cm, bottomMargin=1.2*cm)
    styles = getSampleStyleSheet()
    story = []
    story.append(Paragraph(f"<para align='center'><font size=16><b>Relatório vs {club}</b></font></para>", styles['Normal']))
    story.append(Spacer(1,12))
    story += _table(agg_df, f"Estatísticas vs {club}")
    doc.build(story)
    return buf.getvalue()
