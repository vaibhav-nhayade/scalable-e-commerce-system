from src.evaluation.evaluate_recommenders import (
    evaluate_recommenders
)


def main():
    evaluate_recommenders(
        top_n=10,
        top_k=20
    )


if __name__ == "__main__":
    main()