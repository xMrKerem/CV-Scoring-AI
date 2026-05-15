import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from ml.train.train_classifier import main as train_domain_classifier
from ml.train.train_regressor import main as train_quality_regressor


def main():
    train_domain_classifier()
    train_quality_regressor()


if __name__ == "__main__":
    main()
