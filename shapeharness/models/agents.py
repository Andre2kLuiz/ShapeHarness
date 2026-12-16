from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Agent:
    name: str
    template: str
    needs_slice: bool = False

    def render(self, slice_num: int | None = None) -> str:
        """Preenche o template. Usa replace em vez de format para não quebrar com chaves do texto."""
        text = self.template
        if self.needs_slice:
            if slice_num is None:
                raise ValueError(f"O agente '{self.name}' precisa de um número de fatia.")
            text = text.replace("{slice}", str(slice_num))
        return text


AGENTS: dict[str, Agent] = {
    "shaper": Agent(
        name="shaper",
        template=(
            "Atue como o agente SHAPER definido em @.solo/AGENTS.md.\n"
            "NÃO preencha arquivos na primeira resposta. Conduza uma entrevista curta em 2 turnos "
            "(máximo 3 perguntas por turno):\n"
            "- Turno 1 (Propósito e Dor): Por que o projeto existe, qual dor resolve, quem usa e qual o critério de sucesso?\n"
            "- Turno 2 (Limites, Caminho Feliz e Stack): Qual o Apetite (prazo máximo), os 3 passos principais do usuário, "
            "os Rabbit Holes, os No-Gos e a Stack?\n"
            "Conteste excessos e corte escopo. Só após minhas respostas do Turno 2, preencha @.solo/PITCH.md "
            "e a seção 'Stack & Regras' de @.solo/SLICES.md.\n"
            "Ao final de cada resposta: se ainda estiver na entrevista, termine com: "
            "'Próximo passo: responda as perguntas acima.' "
            "Só depois de preencher o PITCH.md, termine com: 'Próximo passo: revise o PITCH.md e rode /slicer "
            "(ou `shape prompt slicer` no terminal).'"
        ),
    ),

    "slicer": Agent(
        name="slicer",
        template=(
            "Atue como o agente SLICER definido em @.solo/AGENTS.md.\n"
            "Leia o @.solo/PITCH.md e preencha o @.solo/SLICES.md dividindo o projeto "
            "em 3 a 5 fatias verticais completas (de ponta a ponta). "
            "A Fatia 1 deve validar o Caminho Feliz o mais rápido possível (pode usar dados em memória). "
            "Respeite rigorosamente os No-Gos.\n"
            "Ao final, termine com: 'Próximo passo: abra um chat novo e rode /builder 1 "
            "(ou `shape prompt next` no terminal).'"
        ),
    ),
    "builder": Agent(
        name="builder",
        template=(
            "Atue como o agente BUILDER definido em @.solo/AGENTS.md.\n"
            "Leia @.solo/PITCH.md e @.solo/SLICES.md.\n"
            "Implemente APENAS a Fatia {slice} de ponta a ponta, obedecendo rigorosamente "
            "à seção 'Stack & Regras' (arquivos curtos e zero over-engineering). "
            "Antes de escrever código, liste 3 a 5 passos curtos para concluir a Fatia {slice} "
            "e execute um por vez. Não crie nada fora do escopo e avise quando terminar para eu testar.\n"
            "Ao final, termine com: 'Próximo passo: teste a Fatia {slice} no app e, se funcionar, "
            "rode `shape done {slice}`. Depois, `shape prompt next` para a fatia seguinte.'"
        ),
        needs_slice=True,
    ),
    "review": Agent(
        name="review",
        template=(
            "Atue como o agente REVIEWER definido em @.solo/AGENTS.md.\n"
            "Leia @.solo/PITCH.md e revise o código implementado até agora. "
            "Aponte apenas bugs críticos, falhas de validação de entrada, desvios dos No-Gos "
            "ou pontos que impeçam atingir o critério de Sucesso do ciclo.\n"
            "Ao final, termine com: 'Próximo passo: corrija os itens críticos apontados. "
            "Se todas as fatias estiverem concluídas, rode `shape cycle <nome>` para fechar o ciclo.'"
        ),
    ),
}