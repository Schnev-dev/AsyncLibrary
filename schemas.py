from pydantic import BaseModel, Field

class LivroCreate(BaseModel):
    
    titulo: str = Field(...,min_length=1, max_length=200, examples=["O Senhor dos Anéis"])
    autor: str = Field(...,min_length=1, max_length=150, examples=["J.R.R. Tolkien"])
    ano_publicacao: int = Field(..., gt=0, examples=[1954])
    disponivel: bool = Field(default=True)

class Livro(LivroCreate):
    id: int = Field(...,gt=0, examples=[1])