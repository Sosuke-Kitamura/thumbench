// Downsample a binary grayscale PGM by 2 using a 2x2 box filter.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int reduce(int stream) {
    unsigned w, h;
    char header[100], expected[100];
    if (!fgets(header,sizeof header,stdin) || strcmp(header,"P5\n") ||
        !fgets(header,sizeof header,stdin) || strlen(header)>12 ||
        sscanf(header,"%5u %5u",&w,&h)!=2 || !w || !h ||
        w>16384 || h>16384 || w%2 || h%2) return 1;
    snprintf(expected,sizeof expected,"%u %u\n",w,h);
    if (strcmp(header,expected) || !fgets(header,sizeof header,stdin) ||
        strcmp(header,"255\n")) return 1;

    size_t bytes = (size_t)w * (stream ? 2 : h);
    unsigned char *data = malloc(bytes);
    if (!data) return 1;
    int error = 1;
    if (!stream && fread(data,1,bytes,stdin)!=bytes) goto done;
    if (printf("P5\n%u %u\n255\n",w/2,h/2)<0) goto done;
    for (unsigned y=0; y<h; y+=2) {
        unsigned char *row = stream ? data : data+(size_t)y*w;
        if (stream && fread(row,1,bytes,stdin)!=bytes) goto done;
        // Reuse the consumed prefix of the first row as output.
        for (unsigned x=0; x<w; x+=2)
            row[x/2]=(row[x]+row[x+1]+row[w+x]+row[w+x+1]+2)/4;
        if (fwrite(row,1,w/2,stdout)!=w/2) goto done;
    }
    error = fflush(stdout)!=0;
done:
    free(data);
    return error;
}

int main(int argc, char **argv) {
    if (argc!=2 || (strcmp(argv[1],"full") && strcmp(argv[1],"stream"))) {
        fprintf(stderr,"Usage: thumb full|stream < input.pgm > output.pgm\n");
        return 2;
    }
    if (reduce(!strcmp(argv[1],"stream"))) {
        fprintf(stderr,"Check input format, memory and I/O. Discard partial output.\n");
        return 1;
    }
    return 0;
}
